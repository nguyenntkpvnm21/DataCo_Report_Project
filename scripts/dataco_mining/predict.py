"""Load immutable official artifacts and score placement-time feature frames.

The service baseline was serialized while official.py ran with ``python -m``.
Its original pickle therefore names __main__.ShippingModeBaseline. Resolve only
that legacy class name during loading; never rewrite frozen model bytes or config.
Load only this project's trusted artifacts, whose hashes are checked first.
"""
import sys
import threading
import joblib
import pandas as pd
from . import official as exp

_LOCK=threading.RLock()


def load_frozen_model(model_id):
    frozen=exp.check_freeze()
    spec=next(m for m in frozen['models'] if m['id']==model_id)
    with _LOCK:
        main=sys.modules['__main__'];sentinel=object()
        previous=getattr(main,'ShippingModeBaseline',sentinel)
        try:
            main.ShippingModeBaseline=exp.ShippingModeBaseline
            model=joblib.load(exp.ROOT/spec['model_path'])
        finally:
            if previous is sentinel:delattr(main,'ShippingModeBaseline')
            else:main.ShippingModeBaseline=previous
    return model,spec


def predict_orders(frame,model_id=None):
    frozen=exp.check_freeze()
    model_id=model_id or frozen['primary_model_selected_on_validation']
    model,spec=load_frozen_model(model_id)
    missing=set(spec['features'])-set(frame.columns)
    if missing:raise ValueError('Missing placement-time predictors: '+', '.join(sorted(missing)))
    score=model.predict_proba(exp.model_input(frame,spec))[:,1]
    return pd.DataFrame({'late_probability':score,'late_alert':(score>=spec['threshold']).astype(int)},index=frame.index)
