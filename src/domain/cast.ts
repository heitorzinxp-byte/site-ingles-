export type CharacterId =
  | "bento" | "kennedy" | "brothers" | "roxanne" | "dusty" | "vox" | "maeve" | "juno" | "kai"
  | "ozzie" | "lola" | "pemberton" | "static" | "grimm" | "nova" | "tank" | "isolde";

export type CastMember = { name: string; role: string; art: "approved" | "pending" };

export const CAST: Record<CharacterId, CastMember> = {
  bento: { name: "Bento", role: "Seu parceiro de todo dia", art: "approved" },
  kennedy: { name: "Kennedy", role: "Te pergunta sobre o Brasil, você responde em inglês", art: "approved" },
  brothers: { name: "Paulo, Mario e Gustavo", role: "Contam histórias, só um acerta", art: "approved" },
  roxanne: { name: "Roxanne", role: "Ouvido: cenas e ditados", art: "approved" },
  dusty: { name: "Dusty", role: "Gírias e expressões por dentro", art: "pending" },
  vox: { name: "Vox", role: "Pronúncia e shadowing", art: "pending" },
  maeve: { name: "Maeve", role: "Montar frases", art: "pending" },
  juno: { name: "Juno", role: "Leitura", art: "pending" },
  kai: { name: "Kai Lani", role: "Revisão diária", art: "pending" },
  ozzie: { name: "Ozzie", role: "Desafios surpresa", art: "pending" },
  lola: { name: "Lola Reyes", role: "Músicas", art: "pending" },
  pemberton: { name: "Mr. Pemberton", role: "Gramática", art: "pending" },
  static: { name: "Static", role: "Influenciadores e redes", art: "pending" },
  grimm: { name: "Grimm", role: "Séries e filmes", art: "pending" },
  nova: { name: "Nova", role: "Sua retrospectiva", art: "pending" },
  tank: { name: "Tank", role: "Desbloqueável", art: "pending" },
  isolde: { name: "Isolde", role: "Desbloqueável", art: "pending" },
};
