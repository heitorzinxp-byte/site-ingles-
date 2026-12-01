import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { EPISODES, getEpisode } from "@/content/episodes";
import { Player } from "@/features/episode/Player";
import "@/features/episode/episode.css";

type Params = { params: Promise<{ numero: string }> };

export function generateStaticParams() {
  return EPISODES.map((e) => ({ numero: String(e.number) }));
}

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const ep = getEpisode(Number((await params).numero));
  return { title: ep ? `Episódio ${ep.number}: ${ep.title}` : "Episódio" };
}

export default async function EpisodePage({ params }: Params) {
  const episode = getEpisode(Number((await params).numero));
  if (!episode) notFound();
  return <Player episode={episode} />;
}
