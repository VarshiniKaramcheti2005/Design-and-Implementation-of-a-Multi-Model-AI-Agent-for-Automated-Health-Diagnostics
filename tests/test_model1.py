from models.model1_interpretation import ParameterInterpreterModel1
from core.types import LabParameter, ReferenceRange

def test_model1_basic():
    m1 = ParameterInterpreterModel1(borderline_pct=0.05)
    params = [
        LabParameter(name="Hemoglobin", value=11.0, unit="g/dL", ref=ReferenceRange(low=12.0, high=15.5)),
        LabParameter(name="Hemoglobin", value=12.0, unit="g/dL", ref=ReferenceRange(low=12.0, high=15.5)),
        LabParameter(name="Hemoglobin", value=15.6, unit="g/dL", ref=ReferenceRange(low=12.0, high=15.5)),
    ]
    res = m1.interpret(params)
    assert res[0].status == "LOW"
    assert res[2].status == "HIGH"
