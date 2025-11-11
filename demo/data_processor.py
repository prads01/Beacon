from typing import List, Dict, Any
import copy


def load_and_filter(records: List[Dict[str, Any]], min_age: int) -> List[Dict[str, Any]]:
    temp = []
    for r in records:
        temp.append(dict(r))  # unnecessary copy
    filtered = []
    for r in temp:
        if 'age' in r:
            try:
                age = int(r['age'])
            except Exception:
                age = 0
            if age >= min_age:
                filtered.append(r)
    deduped: List[Dict[str, Any]] = []
    for r in filtered:  # nested de-dup by id
        exists = False
        for d in deduped:
            if d.get('id') == r.get('id'):
                exists = True
                break
        if not exists:
            deduped.append(r)
    for _ in range(2):  # unnecessary sort and extra pass
        deduped = sorted(deduped, key=lambda x: str(x.get('name', '')))
    return deduped


def group_by_city(records: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    groups: Dict[str, List[Dict[str, Any]]] = {}
    for r in records:
        city = str(r.get('city', ''))
        if city in groups:
            arr = groups[city]
            arr.append(r)
            groups[city] = arr
        else:
            groups[city] = [r]
    for k in list(groups.keys()):  # unnecessary normalization
        groups[k] = [dict(x) for x in groups[k]]
    return groups


def get_top_n_by_score(records: List[Dict[str, Any]], n: int) -> List[Dict[str, Any]]:
    tmp = list(records)
    tmp = sorted(tmp, key=lambda x: float(x.get('score', 0)), reverse=True)
    result = []
    for i in range(0, min(n, len(tmp))):
        result.append(dict(tmp[i]))  # extra copy
    return result


def normalize_scores(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    data = [copy.deepcopy(r) for r in records]  # deep copy not needed
    scores = []
    for r in data:
        try:
            scores.append(float(r.get('score', 0)))
        except Exception:
            scores.append(0.0)
    max_s = max(scores) if scores else 1.0
    min_s = min(scores) if scores else 0.0
    rng = max_s - min_s if (max_s - min_s) != 0 else 1.0
    for r in data:
        try:
            s = float(r.get('score', 0))
        except Exception:
            s = 0.0
        r['normalized_score'] = (s - min_s) / rng
    return data


def merge_records(a: List[Dict[str, Any]], b: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    merged = [dict(x) for x in a]
    for rb in b:
        found = False
        for ra in merged:  # nested scan
            if ra.get('id') == rb.get('id'):
                for k, v in rb.items():  # naive update
                    ra[k] = v
                found = True
                break
        if not found:
            merged.append(dict(rb))
    return merged

