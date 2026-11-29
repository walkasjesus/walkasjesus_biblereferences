import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

import yaml

DATA_DIR = Path(__file__).resolve().parent
BIBLE_REF_FIELDS = (
    'bible_ref', 'bible_ref_positive_negative', 'bible_ref_ot_nr',
    'bible_ref_ot_rambam_id', 'bible_ref_ot_rambam_title', 'bible_ref_author',
    'bible_ref_type',
)

def convert_csv_to_yaml(csv_file_path, yaml_file_path):
    data = defaultdict(lambda: defaultdict(list))
    with open(csv_file_path, encoding='utf-8-sig', newline='') as csv_file:
        reader = csv.DictReader(csv_file, delimiter=';')
        for row in reader:
            step = row['step']
            if not step or None in row or None in row.values():
                raise ValueError(f'Invalid commandments CSV row at line {reader.line_num}')
            for key, value in row.items():
                if key != 'step' and key not in BIBLE_REF_FIELDS and value:
                    data[step][key].append(value)
            data[step]['bible_refs'].append({key: row[key] for key in BIBLE_REF_FIELDS})

    formatted_data = []
    for step, attributes in data.items():
        item = {'step': step}
        for key, values in attributes.items():
            item[key] = values if key in {'bible_refs', 'questions'} or len(values) > 1 else values[0]
        formatted_data.append(item)

    output = yaml.safe_dump(formatted_data, allow_unicode=True, sort_keys=False, width=sys.maxsize)
    Path(yaml_file_path).write_text(output, encoding='utf-8', newline='\n')

    print(f"YAML data has been written to {yaml_file_path}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Convert commandments CSV to YAML.')
    parser.add_argument('source', nargs='?', type=Path, default=DATA_DIR / 'commandments.csv')
    parser.add_argument('destination', nargs='?', type=Path, default=DATA_DIR / 'commandments.yaml')
    args = parser.parse_args()
    convert_csv_to_yaml(args.source, args.destination)