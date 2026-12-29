from pilot import tasks, Path, json

if __name__ == '__main__':
    rows=tasks()
    Path('prompts.json').write_text(json.dumps([r[3] for r in rows],indent=2))
    Path('answers.json').write_text(json.dumps([r[:3]+(r[4],) for r in rows],indent=2))
