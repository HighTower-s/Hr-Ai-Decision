const API_URL = process.env.API_URL ?? "http://127.0.0.1:8000";

export async function POST(request: Request) {
  const body = await request.formData();
  try {
    const response = await fetch(`${API_URL}/analyze`, { method: "POST", body });
    return new Response(response.body, {
      status: response.status,
      headers: { "Content-Type": response.headers.get("Content-Type") ?? "application/json" },
    });
  } catch {
    return Response.json({ detail: "The analysis API is not running. Please start it and try again" }, { status: 502 });
  }
}
