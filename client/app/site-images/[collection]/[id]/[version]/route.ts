import { imageOwnerIdPattern, imageVersionPattern, proxyUploadedImage } from "@/app/lib/image-response";
import { siteApiUrl } from "@/app/lib/site";

export async function GET(
  _request: Request,
  { params }: { params: Promise<{ collection: string; id: string; version: string }> },
) {
  const { collection, id, version } = await params;
  if ((collection !== "equipment" && collection !== "team")
    || !imageOwnerIdPattern.test(id) || !imageVersionPattern.test(version)) {
    return new Response(null, { status: 404 });
  }
  return proxyUploadedImage(`${siteApiUrl}/images/${collection}/${id}/${version}`);
}
