import json

def convert_to_custom_format(components, connections):
    output = {
        "components": [],
        "connections": []
    }

    for comp in components:
        output["components"].append({
            "type": comp["type"],
            "variables": comp.get("variables", {})
        })

    for conn in connections:
        output["connections"].append({
            "from": conn["from"],
            "to": conn["to"]
        })

    return json.dumps(output, indent=2)
