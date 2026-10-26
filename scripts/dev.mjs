// Servidor local do showroom (dist/) em http://127.0.0.1:4173 — sem dependências externas.
import { join } from "node:path";
import { serve } from "./lib/serve.mjs";

const { base } = await serve(join(process.cwd(), "dist"), Number(process.env.PORT ?? 4173));
console.log(`Showroom em ${base}`);
