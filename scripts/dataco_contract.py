"""Shared official business contract and exact clean-CSV controls.

This module never connects to SQL Server, executes ETL, or edits the OLAP workbook.
"""
from pathlib import Path
from decimal import Decimal
import hashlib
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/processed/DataCoSupplyChainDataset_clean.csv'
CONTRACT = ROOT / 'analysis/business_questions.json'
OUT = ROOT / 'reports/naturalkeys_validation'
MONEY = ['Sales', 'Order Item Discount', 'Order Item Total', 'Order Profit Per Order']
LOC = ['Market', 'Order Region', 'Order Country', 'Order State', 'Order City']
ORDER = ['Customer Id', 'order date (DateOrders)', 'shipping date (DateOrders)',
         'Shipping Mode', 'Type', 'Order Status', 'Delivery Status', 'Late_delivery_risk',
         'Days for shipping (real)', 'Days for shipment (scheduled)', *LOC]
DIMENSIONS = {'DimDate': 1133, 'DimCustomer': 20652, 'DimProduct': 118,
              'DimCategory': 51, 'DimDepartment': 11, 'DimDestination': 3772,
              'DimShippingMode': 4, 'DimTransactionType': 4,
              'DimOrderStatus': 9, 'DimDeliveryStatus': 4}
MEASURE_NAMES = dict(zip(
    ['LineCount', 'DistinctOrderId', 'Quantity', 'SalesBeforeDiscount', 'DiscountAmount',
     'SalesAfterDiscount', 'ProfitAmount', 'AOV', 'ProfitMargin', 'OrderCount',
     'CanceledOrderCount', 'EligibleOrderCount', 'LateOrderCount',
     'EligibleActualShippingDays', 'LateDeliveryRate', 'AverageActualShippingDays',
     'ShippingCancellationRate'],
    ['Line Count', 'Distinct Orders', 'Quantity', 'Sales Before Discount', 'Discount Amount',
     'Sales After Discount', 'Profit Amount', 'Average Order Value', 'Profit Margin',
     'Order Count', 'Canceled Order Count', 'Eligible Order Count', 'Late Order Count',
     'Eligible Actual Shipping Days', 'Late Delivery Rate', 'Average Actual Shipping Days',
     'Shipping Cancellation Rate']))


def contract():
    return json.loads(CONTRACT.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_source():
    fields = list(dict.fromkeys(['Order Item Id', 'Order Id', 'Product Card Id', 'Product Name',
        'Category Id', 'Category Name', 'Department Id', 'Department Name', 'Customer Segment',
        'Customer City', 'Customer State', 'Customer Country', 'Order Item Quantity', *ORDER, *MONEY]))
    d = pd.read_csv(SOURCE, dtype=str, keep_default_na=False, usecols=fields, encoding='utf-8-sig')
    assert len(d) == 180519 and d['Order Item Id'].is_unique
    assert d.ne('').all().all(), 'Missing required analytical input'
    assert not d.groupby('Order Id')[ORDER].nunique(dropna=False).gt(1).any().any()
    for col in MONEY:
        d[col] = d[col].map(Decimal)
    for col in ['Order Item Quantity', 'Days for shipping (real)', 'Days for shipment (scheduled)']:
        d[col] = d[col].map(int)
    orders = d[['Order Id', *ORDER]].drop_duplicates('Order Id').copy()
    return d, orders


def financial(d):
    return {'LineCount': len(d), 'DistinctOrderId': int(d['Order Id'].nunique()),
            'Quantity': int(d['Order Item Quantity'].sum()),
            **{k: format(sum(d[c], Decimal(0)), '.9f') for c, k in zip(MONEY,
                ['SalesBeforeDiscount', 'DiscountAmount', 'SalesAfterDiscount', 'ProfitAmount'])}}


def delivery(orders):
    e = orders['Delivery Status'].ne('Shipping canceled')
    late = e & orders['Late_delivery_risk'].eq('1')
    n = int(e.sum()); count = len(orders); canceled = count - n
    days = int(orders.loc[e, 'Days for shipping (real)'].sum())
    return {'OrderCount': count, 'CanceledOrderCount': canceled, 'EligibleOrderCount': n,
            'LateOrderCount': int(late.sum()), 'NonLateOrderCount': n - int(late.sum()),
            'ActualShippingDays': int(orders['Days for shipping (real)'].sum()),
            'ScheduledShippingDays': int(orders['Days for shipment (scheduled)'].sum()),
            'EligibleActualShippingDays': days,
            'LateDeliveryRate': str(Decimal(int(late.sum())) / n) if n else None,
            'AverageActualShippingDays': str(Decimal(days) / n) if n else None,
            'ShippingCancellationRate': str(Decimal(canceled) / count) if count else None}
