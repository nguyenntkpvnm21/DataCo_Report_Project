"""Evaluate saved screenshot observations without calling them runtime captures."""
from decimal import Decimal, ROUND_HALF_UP
from dataco_contract import ROOT, sha


def evaluate(reference, observation):
    result={'test_id':reference['test_id'],'ssas_result':None,'difference':None,
            'conclusion':'NOT VERIFIED','cube_evidence':None,
            'notes':'No saved observation with this exact grain and filter context. Runtime comparison remains pending.'}
    if observation is None:return result
    if observation['context_sha256'] != reference['context_sha256']:
        raise ValueError('Saved observation filter/grain context mismatch: '+reference['test_id'])
    path=ROOT/observation['result_evidence']
    if sha(path)!=observation['result_sha256']:raise ValueError('Saved evidence image has changed: '+str(path))
    assert (ROOT/observation['query_evidence']).is_file()
    observed=Decimal(observation['value']); expected=Decimal(reference['reference_result'])
    result.update(ssas_result=observation['value'],difference=str(observed-expected),
                  cube_evidence=observation['result_evidence'],notes=observation['limitation'])
    places=observation.get('display_decimal_places')
    if places is None:
        assert reference['reference_kind']=='count' and observed==observed.to_integral_value()
        result['conclusion']='PASS (saved evidence)' if observed==expected else 'FAIL'
    else:
        match=observed==expected.quantize(Decimal(1).scaleb(-places),rounding=ROUND_HALF_UP)
        result['conclusion']='PARTIAL (saved display)' if match else 'FAIL'
        result['notes']+=' Exact unrounded CSV expectation is retained; display agreement does not close the strict precision test.'
    return result
