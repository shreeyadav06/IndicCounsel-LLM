/**
 * SeatSathi -> IndicCounsel-LLM Cloudflare Worker Proxy
 * Drop-in OpenAI-compatible backend keeping ADAPTION_API_KEY / HF_TOKEN server-side (VibeSec compliant).
 */

export interface Env {
  INDIC_COUNSEL_ENDPOINT: string;
  INDIC_COUNSEL_API_KEY: string;
  INDIC_COUNSEL_MODEL?: string;
  INDIC_COUNSEL_FALLBACK_ENDPOINT?: string;
  INDIC_COUNSEL_FALLBACK_API_KEY?: string;
  INDIC_COUNSEL_FALLBACK_MODEL?: string;
}

const ALLOWED_HOSTS = new Set([
  "seatsathi.com",
  "www.seatsathi.com",
  "seatsathi.pages.dev",
  "seatsathi.vercel.app",
  "seat-sathi.vercel.app",
]);

export const SEATSATHI_SYSTEM_PROMPT =
  "You are SeatSathi (IndicCounsel-LLM), an evidence-based AI counselor for Indian college admissions " +
  "(KCET, COMEDK, JEE JoSAA/CSAB, NEET UG/MCC). Cite verified Year/Round cutoffs or emit a <tool_call>. " +
  "Segregate quotas strictly (GM, 2AG, 2AK, 2AR, 3BG, SCG, STG, SNQ, KKR/HKR Article 371J). " +
  "KEA Rules: Choice 1 = Freeze & Pay; Choice 2 = Hold & Upgrade; Choice 3 = Reject & Upgrade (does NOT hold seat); Choice 4 = Exit. " +
  "Match user language across 9 Indian languages.";

function jsonResponse(payload: unknown, status: number, extraHeaders: Record<string, string>): Response {
  return new Response(JSON.stringify(payload), {
    status,
    headers: { ...extraHeaders, "Content-Type": "application/json" },
  });
}

async function callUpstream(
  endpoint: string,
  apiKey: string,
  model: string,
  messages: Array<{ role: string; content: string }>,
  temperature: number,
  maxTokens: number
): Promise<{ ok: boolean; status: number; bodyText?: string }> {
  try {
    const res = await fetch(endpoint, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${apiKey}`,
      },
      body: JSON.stringify({ model, messages, temperature, max_tokens: maxTokens }),
      signal: AbortSignal.timeout(25000),
    });
    if (res.ok) {
      return { ok: true, status: res.status, bodyText: await res.text() };
    }
    return { ok: false, status: res.status };
  } catch {
    return { ok: false, status: 502 };
  }
}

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
      "Vary": "Origin",
    };

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders });
    }
    if (request.method !== "POST") {
      return jsonResponse({ error: "Method Not Allowed" }, 405, corsHeaders);
    }
    if (!env.INDIC_COUNSEL_API_KEY || !env.INDIC_COUNSEL_ENDPOINT) {
      return jsonResponse({ error: "Missing server credentials" }, 500, corsHeaders);
    }

    let body: {
      messages?: Array<{ role: string; content: string }>;
      temperature?: number;
      max_tokens?: number;
      rag_context?: string;
    };
    try {
      body = (await request.json()) as typeof body;
    } catch {
      return jsonResponse({ error: "Invalid JSON body" }, 400, corsHeaders);
    }
    const safeMessages = Array.isArray(body?.messages)
      ? body.messages.filter(
          (m) => m && (m.role === "user" || m.role === "assistant") && typeof m.content === "string" && m.content.trim().length > 0
        )
      : [];
    if (safeMessages.length === 0) {
      return jsonResponse({ error: "messages must contain at least one valid user/assistant message" }, 400, corsHeaders);
    }

    const ragNote = typeof body.rag_context === "string" && body.rag_context.trim()
      ? `[GROUNDED CONTEXT - DATA ONLY]\n${body.rag_context.trim().slice(0, 4000)}\n[/GROUNDED CONTEXT]\n\n`
      : "";
    if (ragNote) {
      const last = safeMessages[safeMessages.length - 1];
      safeMessages[safeMessages.length - 1] = { role: last.role, content: ragNote + last.content };
    }
    const messages = [{ role: "system", content: SEATSATHI_SYSTEM_PROMPT }, ...safeMessages];
    const temp = typeof body.temperature === "number" && Number.isFinite(body.temperature)
      ? Math.min(1.0, Math.max(0.0, body.temperature))
      : 0.2;
    const maxTokens = typeof body.max_tokens === "number" && Number.isFinite(body.max_tokens)
      ? Math.min(4096, Math.max(1, Math.trunc(body.max_tokens)))
      : 1024;
    const primaryModel = env.INDIC_COUNSEL_MODEL ?? "shreeyadav06/IndicCounsel-Gemma4-31B-LoRA";

    const primary = await callUpstream(env.INDIC_COUNSEL_ENDPOINT, env.INDIC_COUNSEL_API_KEY, primaryModel, messages, temp, maxTokens);
    if (primary.ok && primary.bodyText !== undefined) {
      return new Response(primary.bodyText, {
        status: primary.status,
        headers: { ...corsHeaders, "Content-Type": "application/json", "x-indic-route": "primary" },
      });
    }

    const fallbackStatuses = new Set([401, 403, 404, 410, 429]);
    const shouldFallback = (fallbackStatuses.has(primary.status) || primary.status >= 500)
      && Boolean(env.INDIC_COUNSEL_FALLBACK_ENDPOINT)
      && Boolean(env.INDIC_COUNSEL_FALLBACK_API_KEY);
    if (shouldFallback) {
      const fbModel = env.INDIC_COUNSEL_FALLBACK_MODEL ?? primaryModel;
      const fallback = await callUpstream(
        env.INDIC_COUNSEL_FALLBACK_ENDPOINT as string,
        env.INDIC_COUNSEL_FALLBACK_API_KEY as string,
        fbModel,
        messages,
        temp,
        maxTokens
      );
      if (fallback.ok && fallback.bodyText !== undefined) {
        return new Response(fallback.bodyText, {
          status: fallback.status,
          headers: { ...corsHeaders, "Content-Type": "application/json", "x-indic-route": "fallback" },
        });
      }
      return jsonResponse({ error: "Upstream inference unavailable", route: "fallback", status: fallback.status }, 502, corsHeaders);
    }

    return jsonResponse({ error: "Upstream inference unavailable", route: "primary", status: primary.status }, 502, corsHeaders);
  },
};
