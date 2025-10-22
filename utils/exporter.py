import csv, os
from typing import List, Dict

def export_to_csv(data: List[Dict], filename: str):
    if not data:
        print('No data to export.')
        return
    keys = ['platform','username','post_url','like_count','comment_count','share_count','text']
    os.makedirs(os.path.dirname(filename) or '.', exist_ok=True)
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for row in data:
            out = {k: row.get(k, None) for k in keys}
            writer.writerow(out)
    print(f'Exported CSV -> {filename}')
