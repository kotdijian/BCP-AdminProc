"""Decompose paired changes by baseline stratum and by reference strength."""
from evaluate_v31 import D, QUOTA, read, write


def breakdown():
    rows = read(D / 'predictions.csv')
    assert len(rows) == 100
    output = []
    for group, labels in [('stratum', QUOTA), ('gold_strength', ['0','1','2','3','NA'])]:
        for label in labels:
            subset = [r for r in rows if r[group] == label]
            for axis, fields in [('class', ['class']), ('sub_AB', ['class','sub']),
                                 ('strength', ['strength']), ('all_fields', ['class','sub','strength'])]:
                selected = [r for r in subset if axis != 'sub_AB' or r['gold_class'] in ('A','B')]
                def hits(version):
                    return {r['uid'] for r in selected
                            if all(r[version+'_'+k] == r['gold_'+k] for k in fields)}
                a,b = hits('v2'),hits('v31')
                output.append(dict(group=group,label=label,axis=axis,n=len(selected),
                                   v2_correct=len(a),v31_correct=len(b),
                                   gained=len(b-a),lost=len(a-b)))
    write(D / 'breakdown.csv',output)


if __name__ == '__main__':
    breakdown()
