import { treatmentsApiUrl } from "@/app/lib/treatments";
import { imageOwnerIdPattern, imageVersionPattern, proxyUploadedImage } from "@/app/lib/image-response";

export async function GET(
  _request: Request,
  { params }: { params: Promise<{ id: string; version: string }> },
) {
  const { id, version } = await params;
  if (!imageOwnerIdPattern.test(id) || !imageVersionPattern.test(version)) {
    return new Response(null, { status: 404 });
  }

  return proxyUploadedImage(`${treatmentsApiUrl}/${id}/image/${version}`);
}
