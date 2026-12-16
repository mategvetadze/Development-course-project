import { StudentWorkspace } from "@/components/StudentWorkspace";
import { getLatestPublishedSet } from "@/lib/cards";

export const dynamic = "force-dynamic";

export default async function HomePage({
  searchParams,
}: {
  searchParams: Promise<{ src?: string | string[]; view?: string }>;
}) {
  const query = await searchParams;
  const source = typeof query.src === "string" ? query.src : "other";
  let set = null as Awaited<ReturnType<typeof getLatestPublishedSet>>;
  let error: string | null = null;

  try {
    set = await getLatestPublishedSet();
  } catch {
    error = "კვირის ბარათები ვერ ჩაიტვირთა. განაახლეთ გვერდი და სცადეთ ხელახლა.";
  }

  const view = query.view;
  const initialView = view === "cards" || view === "saved" || view === "notifications" || view === "settings" || view === "profile" || view === "account" || view === "history"
    ? view : query.src ? "cards" : "feed";
  return <StudentWorkspace cardSet={set} cardError={error} source={source} initialView={initialView} />;
}
