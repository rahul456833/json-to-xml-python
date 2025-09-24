from flask import Flask, Response
import json
import xml.etree.ElementTree as ET

app = Flask(__name__)

# Function to format XML nicely
def indent(elem, level=0):
    i = "\n" + level*"    "
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = i + "    "
        for child in elem:
            indent(child, level+1)
        if not child.tail or not child.tail.strip():
            child.tail = i
    else:
        if level and (not elem.tail or not elem.tail.strip()):
            elem.tail = i

# Function to convert JSON to XML recursively
def json_to_xml(parent, data, name=None):
    if isinstance(data, dict):
        elem = ET.SubElement(parent, 'object')
        if name: elem.set('name', str(name))
        for k, v in data.items():
            json_to_xml(elem, v, k)
    elif isinstance(data, list):
        elem = ET.SubElement(parent, 'array')
        if name: elem.set('name', str(name))
        for item in data:
            json_to_xml(elem, item)
    elif isinstance(data, bool):
        elem = ET.SubElement(parent, 'boolean')
        if name: elem.set('name', str(name))
        elem.text = 'true' if data else 'false'
    elif data is None:
        elem = ET.SubElement(parent, 'null')
        if name: elem.set('name', str(name))
    elif isinstance(data, (int, float)):
        elem = ET.SubElement(parent, 'number')
        if name: elem.set('name', str(name))
        elem.text = str(data)
    elif isinstance(data, str):
        elem = ET.SubElement(parent, 'string')
        if name: elem.set('name', str(name))
        elem.text = data
    else:
        elem = ET.SubElement(parent, 'string')
        if name: elem.set('name', str(name))
        elem.text = str(data)

# Route to convert JSON file to XML
@app.route("/convert", methods=["GET"])
def convert_from_file():
    try:
        with open("input.json", "r") as f:
            data = json.load(f)
    except FileNotFoundError:
        return Response("input.json not found in the project folder.", status=404)
    except json.JSONDecodeError:
        return Response("input.json contains invalid JSON.", status=400)

    if isinstance(data, dict):
        root = ET.Element("object")
        for k, v in data.items():
            json_to_xml(root, v, k)
    elif isinstance(data, list):
        root = ET.Element("array")
        for item in data:
            json_to_xml(root, item)
    else:
        return Response("Invalid top-level JSON", status=400)

    indent(root)
    xml_str = ET.tostring(root, encoding="utf-8", xml_declaration=True)

    return Response(xml_str, mimetype="application/xml")

if __name__ == "__main__":
    app.run(debug=True)
