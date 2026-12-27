// Keep both production hosts on the same encrypted snapshot store.
const upstream = "https://ward-program-planner.netlify.app";
export const config = { api: { bodyParser: false } };
export default async function program(req, res) {
  const id = new URL(req.url, upstream).searchParams.get("id");
  if (!/^[a-f0-9]{64}$/.test(id || "")) return res.status(400).end();
  const init = { method: req.method, redirect: "error", signal: AbortSignal.timeout(10000) };
  if (req.method === "POST") {
    const type = req.headers["content-type"];
    if (type !== "application/octet-stream" || req.headers.origin !== "https://" + req.headers.host)
      return res.status(403).end();
    let size = 0;
    const chunks = [];
    for await (const chunk of req) {
      size += chunk.length;
      if (size > 210000) return res.status(413).end();
      chunks.push(chunk);
    }
    init.body = Buffer.concat(chunks);
    init.headers = { "Content-Type": type, Origin: upstream };
  } else if (req.method !== "GET") return res.status(405).end();
  const result = await fetch(upstream + "/.netlify/functions/program?id=" + id, init);
  res.setHeader("Cache-Control", "private, no-store");
  res.setHeader("Content-Type", "application/octet-stream");
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.status(result.status).end(Buffer.from(await result.arrayBuffer()));
}
