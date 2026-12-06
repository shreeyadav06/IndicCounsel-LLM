/**
 * SeatSathi -> IndicCounsel-LLM Cloudflare Worker Proxy
 * Drop-in OpenAI-compatible backend keeping ADAPTION_API_KEY / HF_TOKEN server-side (VibeSec compliant).
 */

export interface Env {
  INDIC_COUNSEL_ENDPOINT: string; // e.g. https://api.prod.adaptionlabs.ai/api/v1/chat/completions or vLLM URL
  INDIC_COUNSEL_API_KEY: string;
  INDIC_COUNSEL_MODEL?: string;
}

const ALLOWED_HOSTS = new Set([
  "seatsathi.com",
  "www.seatsathi.com",
  "seatsathi.pages.dev",
  "seatsathi.vercel.app",
  "seat-sathi.vercel.app",
]);

const SEATSATHI_SYSTEM_PROMPT =
  "You are SeatSathi (IndicCounsel-LLM), an evidence-based AI counselor for Indian college admissions " +
  "(KCET, COMEDK, JEE JoSAA/CSAB, NEET UG/MCC). Cite verified Year/Round cutoffs or emit a <tool_call>. " +
  "Segregate quotas strictly (GM, 2AG, 2AK, 2AR, 3BG, SCG, STG, SNQ, KKR/HKR Article 371J). " +
  "Enforce KEA Choice 1-4 (Choice 2 holds & upgrades; Choice 3 surrenders seat) and match user language across 9 Indian languages.";

function isAllowedOrigin(origin: string | null): boolean {
  if (!origin) return false;
  try {
    const { hostname, host } = new URL(origin);
    if (hostname === "localhost" || hostname === "127.0.0.1") return true;
    return ALLOWED_HOSTS.has(host.toLowerCase()) || host.toLowerCase().endsWith(".seat-sathi.vercel.app");
  } catch {
    return false;
  }
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const origin = request.headers.get("Origin");
    const corsHeaders: Record<string, string> = {
      "Access-Control-Allow-Origin": isAllowedOrigin(origin) && origin ? origin : "https://seat-sathi.vercel.app",
      "Access-Control-Allow-Methods": "POST, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
    };

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders });
    }
    if (request.method !== "POST") {
      return new Response("Method Not Allowed", { status: 405, headers: corsHeaders });
    }
    if (!env.INDIC_COUNSEL_API_KEY || !env.INDIC_COUNSEL_ENDPOINT) {
      return new Response("Missing server credentials", { status: 500, headers: corsHeaders });
    }

    const body = (await request.json()) as { messages?: Array<{ role: string; content: string }>; temperature?: number; max_tokens?: number };
    const messages = [{ role: "system", content: SEATSATHI_SYSTEM_PROMPT }, ...(body.messages ?? [])];

    const upstream = await fetch(env.INDIC_COUNSEL_ENDPOINT, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${env.INDIC_COUNSEL_API_KEY}`,
      },
      body: JSON.stringify({
        model: env.INDIC_COUNSEL_MODEL ?? "indic-counsel-gemma4-31b",
        messages,
        temperature: body.temperature ?? 0.2,
        max_tokens: body.max_tokens ?? 1024,
      }),
    });

    const data = await upstream.text();
    return new Response(data, {
      status: upstream.status,
      headers: { ...corsHeaders, "Content-Type": "application/json" },
    });
  },
};
