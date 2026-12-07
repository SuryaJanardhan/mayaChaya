/** Convert pinned, single-file Mesh2Motion GLBs for Blender 4.3. */
import { readFile, writeFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const [decoderPath, inputPath, outputPath] = process.argv.slice(2);
if (!decoderPath || !inputPath || !outputPath) {
    throw new Error("Usage: node decompress_motion_glb.mjs <decoder.mjs> <input.glb> <output.glb>");
}
const decoder = await readFile(decoderPath);
const digest = createHash("sha256").update(decoder).digest("hex");
if (digest !== "d7ecda608bd766b28abd3009dc740eeae3f4f72414b2eab460bb3c890815d5dd") {
    throw new Error("Unexpected meshoptimizer 0.24.0 decoder checksum");
}
const { MeshoptDecoder } = await import(pathToFileURL(resolve(decoderPath)));
await MeshoptDecoder.ready;

const source = await readFile(inputPath);
const headerLength = source.readUInt32LE(12);
const bodyOffset = 28 + headerLength;
if (source.toString("ascii", 0, 4) !== "glTF" || source.readUInt32LE(4) !== 2) {
    throw new Error("Expected a glTF 2 binary");
}
const metadata = JSON.parse(source.toString("utf8", 20, 20 + headerLength));
const binary = source.subarray(bodyOffset);
const buffers = [binary];
let size = binary.length;
const extension = "EXT_meshopt_compression";
for (const view of metadata.bufferViews) {
    const compressed = view.extensions?.[extension];
    if (!compressed) {
        if (view.buffer !== 0) throw new Error("Unsupported external buffer");
        continue;
    }
    if (compressed.buffer !== 0) throw new Error("Expected an embedded compressed buffer");
    const start = compressed.byteOffset ?? 0;
    const end = start + compressed.byteLength;
    if (end > binary.length || view.byteLength !== compressed.count * compressed.byteStride) {
        throw new Error("Invalid compressed view bounds");
    }
    const decoded = Buffer.alloc(view.byteLength);
    MeshoptDecoder.decodeGltfBuffer(decoded, compressed.count, compressed.byteStride,
        binary.subarray(start, end), compressed.mode, compressed.filter);
    const padding = (4 - (size % 4)) % 4;
    if (padding) buffers.push(Buffer.alloc(padding));
    size += padding;
    Object.assign(view, { buffer: 0, byteOffset: size });
    delete view.extensions[extension];
    if (!Object.keys(view.extensions).length) delete view.extensions;
    buffers.push(decoded);
    size += decoded.length;
}
metadata.buffers = [{ byteLength: size }];
for (const key of ["extensionsUsed", "extensionsRequired"]) {
    if (metadata[key]) metadata[key] = metadata[key].filter((name) => name !== extension);
    if (!metadata[key]?.length) delete metadata[key];
}
const json = Buffer.from(JSON.stringify(metadata));
const jsonPadding = Buffer.alloc((4 - (json.length % 4)) % 4, 0x20);
const binPadding = Buffer.alloc((4 - (size % 4)) % 4);
const header = Buffer.alloc(20);
header.write("glTF");
header.writeUInt32LE(2, 4);
header.writeUInt32LE(28 + json.length + jsonPadding.length + size + binPadding.length, 8);
header.writeUInt32LE(json.length + jsonPadding.length, 12);
header.write("JSON", 16);
const chunk = Buffer.alloc(8);
chunk.writeUInt32LE(size + binPadding.length);
chunk.write("BIN\0", 4);
await writeFile(outputPath, Buffer.concat([header, json, jsonPadding, chunk, ...buffers, binPadding]));
