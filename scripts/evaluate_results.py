"""Summarize real per-fruit labels and predictions, including abstentions in denominator."""
import argparse
import csv
import json
from pathlib import Path

NAMES=['mentah','setengah_matang','matang']


def evaluate(path):
    matrix=[[0]*4 for _ in range(3)]
    ids=set();size_errors=[]
    with path.open(encoding='utf-8-sig',newline='') as source:
        for row in csv.DictReader(source):
            fruit_id=row.get('fruit_id','').strip()
            truth=row.get('ground_truth','').strip()
            predicted=row.get('prediction','').strip()
            if not fruit_id or fruit_id in ids:raise ValueError('Setiap baris harus memiliki ID buah unik; frame berulang bukan buah baru.')
            if truth not in NAMES or predicted not in NAMES+['tolak','tidak_terdeteksi']:
                raise ValueError('Label manual/prediksi tidak sesuai tiga kelas atau status tolak/tidak_terdeteksi.')
            ids.add(fruit_id)
            matrix[NAMES.index(truth)][NAMES.index(predicted) if predicted in NAMES else 3]+=1
            if row.get('diameter_manual_cm') and row.get('diameter_estimated_cm'):
                import math
                a,b=float(row['diameter_manual_cm']),float(row['diameter_estimated_cm'])
                if not math.isfinite(a) or not math.isfinite(b) or min(a,b)<=0:raise ValueError('Ukuran harus positif dan finite.')
                size_errors.append(abs(a-b))
    if not ids:raise ValueError('CSV belum berisi hasil nyata.')
    correct=sum(matrix[i][i] for i in range(3))
    return {'total_fruits':len(ids),'correct':correct,'accuracy_percent':correct/len(ids)*100,
            'rows_ground_truth':NAMES,'columns_prediction':NAMES+['tolak_atau_tidak_terdeteksi'],
            'confusion_matrix_3x4':matrix,'confusion_matrix_3x3':[row[:3] for row in matrix],
            'rejected_per_class':[row[3] for row in matrix],
            'meets_assignment_minimum_count':all(sum(row)>=10 for row in matrix),
            'diameter_valid_count':len(size_errors),'diameter_invalid_or_missing_count':len(ids)-len(size_errors),
            'diameter_mae_cm':sum(size_errors)/len(size_errors) if size_errors else None}


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('csv',type=Path)
    parser.add_argument('--output',type=Path,default=Path('data/evaluation/results.json'))
    args=parser.parse_args()
    try:result=evaluate(args.csv)
    except ValueError as exc:raise SystemExit(str(exc)) from None
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
