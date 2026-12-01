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
  vox: { name: "Vox", role: "Pronúncia e shadowing", art: "approved" },
  maeve: { name: "Maeve", role: "Montar frases", art: "approved" },
  juno: { name: "Juno", role: "Leitura", art: "approved" },
  kai: { name: "Kai Lani", role: "Revisão diária", art: "approved" },
  ozzie: { name: "Ozzie", role: "Desafios surpresa", art: "approved" },
  lola: { name: "Lola Reyes", role: "Músicas", art: "approved" },
  pemberton: { name: "Mr. Pemberton", role: "Gramática", art: "approved" },
  static: { name: "Static", role: "Influenciadores e redes", art: "approved" },
  grimm: { name: "Grimm", role: "Séries e filmes", art: "pending" },
  nova: { name: "Nova", role: "Sua retrospectiva", art: "pending" },
  tank: { name: "Tank", role: "Desbloqueável", art: "pending" },
  isolde: { name: "Isolde", role: "Desbloqueável", art: "pending" },
};
