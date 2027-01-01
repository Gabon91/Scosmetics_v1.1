export const imageVersionPattern = /^[a-f0-9]{32}$/;
export const imageOwnerIdPattern = /^[1-9]\d{0,9}$/;

export async function proxyUploadedImage(url: string) {
  try {
    const image = await fetch(url, { cache: "no-store", signal: AbortSignal.timeout(6000) });
    if (image.status === 404) return new Response(null, { status: 404 });
    if (!image.ok || image.headers.get("content-type") !== "image/webp") {
      return new Response(null, { status: 502 });
    }
    return new Response(image.body, {
      headers: {
        "Content-Type": "image/webp",
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
      },
    });
  } catch {
    return new Response(null, { status: 502 });
  }
}
