import json


def render(report, machine=False, color=False):
    if machine:
        return json.dumps(report, sort_keys=True, indent=2)
    colors = dict(SUPPORTED=32, CONTRADICTED=31, UNSUPPORTED=33, PARTIAL=35)
    lines = []
    for r in report["claims"]:
        label = r["verdict"]
        if color:
            label = f"\033[{colors.get(label,36)}m{label}\033[0m"
        lines.append(f"{label} [{r['confidence']}] {r['claim']}\n  {r['reason']}\n  Evidence: {r['evidence'] or '-'}")
    lines.append(f"Score: {report['score']} | Unsafe: {report['unsafe']}")
    lines.extend("Untouched: " + x["text"] for x in report["omissions"])
    return "\n".join(lines)
