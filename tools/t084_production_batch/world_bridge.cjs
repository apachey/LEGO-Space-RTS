#!/usr/bin/env node
// Production-only observer: preserve source-ref tags through MPD parents. No conversion
// tables or geometry are changed; provenance is observed around part2ldr.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { spawnSync } = require('node:child_process');

const [converterDir, inputName, outputName, provenanceName] = process.argv.slice(2);
if (![converterDir, inputName, outputName, provenanceName].every(Boolean)) {
  console.error('Usage: node lego_lxf2ldr_bridge.cjs CONVERTER_DIR INPUT.lxf OUTPUT.mpd PROVENANCE.json');
  process.exit(2);
}

class Element {
  constructor([tag, attrs, children]) {
    this.nodeName = tag;
    this.attrs = attrs;
    this.children = children.map(child => new Element(child));
  }
  getAttribute(key) { return Object.prototype.hasOwnProperty.call(this.attrs, key) ? this.attrs[key] : ''; }
  getElementsByTagName(tag) {
    const found = [];
    const walk = element => { for (const child of element.children) { if (child.nodeName === tag) found.push(child); walk(child); } };
    walk(this);
    return found;
  }
  querySelectorAll(selector) {
    let nodes = [this];
    for (const tag of selector.split(/\s*>\s*/)) nodes = nodes.flatMap(node => node.children.filter(child => child.nodeName === tag));
    return nodes;
  }
}
class DOMParser {
  parseFromString(xml) {
    const py = "import sys,json,xml.etree.ElementTree as ET\nr=ET.fromstring(sys.stdin.buffer.read())\ndef n(e): return [e.tag.split('}')[-1],e.attrib,[n(c) for c in e]]\nprint(json.dumps(n(r),separators=(',',':')))";
    const p = spawnSync('python3', ['-c', py], { input: xml, encoding: 'utf8', maxBuffer: 32 * 1024 * 1024 });
    if (p.status !== 0) throw new Error(p.stderr || 'XML parser failed');
    const root = new Element(JSON.parse(p.stdout));
    return { documentElement: root, getElementsByTagName: tag => root.getElementsByTagName(tag), querySelectorAll: query => root.querySelectorAll(query) };
  }
}

const context = { console, DOMParser, Math, Map, Set, Array, Object, String, Number, parseInt, parseFloat, Error, RegExp, JSON };
vm.createContext(context);
for (const name of ['decors_lxf2ldr.jsonp', 'flex_lxf2ldr.jsonp', 'ldraw.xml.p', 'lxf2ldr.js']) {
  const source = fs.readFileSync(path.join(converterDir, name), 'utf8');
  vm.runInContext(source, context, { filename: name, timeout: 15000 });
}
const JSZip = require(path.join(converterDir, 'jszip.js'));
const parts = [];
const original = context.part2ldr;
context.part2ldr = (part, output, markColor) => {
  const start = output.length;
  original(part, output, markColor);
  output.splice(start, 0, "0 !T084_SOURCE_REF " + part.ref + "\r\n");
  parts.push({
    ref: part.ref, designID: part.id, decoration: part.decors, materials: part.colors,
    rows: output.slice(start).filter(row => row.startsWith('1 ')).map(row => row.trim())
  });
};

(async () => {
  const zip = await JSZip.loadAsync(fs.readFileSync(inputName));
  const entry = zip.file('IMAGE100.LXFML');
  if (!entry) throw new Error('IMAGE100.LXFML missing');
  const xml = await entry.async('string');
  context.lxf2ldr(path.basename(inputName), xml, 0, false, text => fs.writeFileSync(outputName, text));
  if (!fs.existsSync(outputName) || fs.statSync(outputName).size === 0) throw new Error('empty converter output');
  fs.writeFileSync(provenanceName, JSON.stringify(parts, null, 2) + '\n');
  console.log(JSON.stringify({ bytes: fs.statSync(outputName).size, sourceParts: parts.length }));
})().catch(error => { console.error(error.stack || error); process.exit(1); });
