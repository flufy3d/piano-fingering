// usage: node predict.mjs notes.json out.json
import fs from "fs";
import "onnxruntime-node"; // registers the CPU backend; the package itself only imports onnxruntime-common
import lib from "@lumikey/piano-fingering-model";
import node from "@lumikey/piano-fingering-model/node";
const [, , i, o] = process.argv;
const res = await lib.predictFingerings(JSON.parse(fs.readFileSync(i)), await node.loadModels());
fs.writeFileSync(o, JSON.stringify(res));
