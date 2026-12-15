import pytest
from scripts.evaluate_results import evaluate


def test_rejects_stay_in_accuracy_denominator(tmp_path):
    data=tmp_path/'actual.csv'
    data.write_text('fruit_id,ground_truth,prediction,diameter_manual_cm,diameter_estimated_cm\na,mentah,mentah,5,5.2\nb,setengah_matang,tolak,,\nc,matang,tidak_terdeteksi,,\n')
    result=evaluate(data)
    assert result['total_fruits']==3 and result['correct']==1
    assert result['accuracy_percent']==pytest.approx(100/3)
    assert sum(map(sum,result['confusion_matrix_3x4']))==3
    assert sum(map(sum,result['confusion_matrix_3x3']))==1
    assert result['diameter_invalid_or_missing_count']==2
    assert not result['meets_assignment_minimum_count']


def test_duplicate_fruit_is_not_a_new_test_sample(tmp_path):
    data=tmp_path/'invalid.csv';data.write_text('fruit_id,ground_truth,prediction\na,mentah,mentah\na,mentah,mentah\n')
    with pytest.raises(ValueError):evaluate(data)
