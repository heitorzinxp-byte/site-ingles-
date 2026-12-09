# Guia de estilo dos vídeos do canal heitorzinxp

Como os vídeos devem ser feitos, montado a partir dos seus pedidos e do retorno sobre as versões anteriores.

---

## 1. Formato
| Item | Padrão |
|---|---|
| Tela | 1080x1920, vertical (Shorts) |
| Duração | entre 60 e 120 s, sempre com o mesmo ritmo animado. Se você pedir uma duração exata, ela é cumprida ao quadro |
| Quadros | 24 ou 30 fps |
| Estilo | pixel art com ampliação em número inteiro: nada de blur ou serrilhado borrado |
| Falas | nenhuma. A história é contada por ação, expressão, som e HUD |
| Áudio | volume final em -14 LUFS (padrão do YouTube), AAC 192k, sem estourar |

## 2. O gancho (0 a 1,5 s)
- O vídeo **começa na ação**: nada de apresentação, logo ou tela parada.
- Mostra **o momento mais forte ou mais misterioso** do vídeo, de preferência um trecho do clímax antecipado.
- Termina com **corte seco** para o início da história.
- O ideal é que o gancho só seja entendido no final, quando a cena aparece de novo "do outro lado". Isso amarra o começo com o fim.
- Som: um impacto grave ou um silêncio súbito. Nada de música entrando devagar.

## 3. A marca d'água
- Texto: **@heitorzinxp**.
- Posição: **centralizada na horizontal, embaixo** (y ≈ 1770 de 1920), igual ao vídeo da Roxanne.
- Aparência: branco **semitransparente (~35%)**, fonte sans **bold** grande (~48 px), sem caixa nem fundo.
- Fica visível **o vídeo inteiro**, inclusive no final.

## 4. A finalização
1. A história fecha com **consequência**: alguém paga um preço, nada se resolve "do nada".
2. **Gancho de continuação** (1 a 2 s): um detalhe que mostra que não acabou.
3. **Tela de like/inscrever:**
   - um personagem **clica de verdade** nos botões, com a mão chegando, apertando e o botão reagindo;
   - acima dele, um **botão dourado em pixel com "heitorzinxp"**;
   - um **clique audível** em cada botão.
4. Corte para preto no tempo exato combinado.

## 5. Roteiro: o que deixa a história boa
- **Uma regra clara que o público entende sem fala.** Exemplo: "ele só existe no escuro". Toda a luta gira em torno dela.
- **Cronômetro visível** (relógio, energia, vida) para criar ansiedade.
- **Cada ação tem motivo e consequência.** Nada de "soco contra soco". Cada golpe tenta ganhar tempo, proteger algo ou virar o jogo.
- **Todos agem ao mesmo tempo** quando faz sentido, não um de cada vez.
- **Poderes e capacidades reais de cada personagem** decidem os momentos importantes.
- **Plantar e colher:** um objeto ou hábito mostrado no começo resolve algo no fim.
- **Escalada:** plano → falha → virada com esperança → queda → sacrifício ou preço → epílogo.
- **Silêncios antes das viradas.** Um respiro de 0,5 a 1 s antes de cada golpe decisivo é o que gera ansiedade.
- **Nenhum plano de luta passa de 3 s.** Toda batida traz informação nova.
- O vilão pode vencer, mas a história tem que ser **realista e épica**.

## 6. Animação: o que não pode acontecer
- **Personagem flutuando:** a sola encosta no chão em todo quadro, com sombra de contato embaixo.
- **Sprite parado sendo arrastado:** corpo sempre vivo (respiração, cabeça, olhos, pequenos ajustes).
- **Cabeça mal encaixada:** pescoço, proporção e olhos sempre conferidos.
- **Golpe sem contato:** mão fecha no braço, golpe entra no corpo, quem apanha perde o equilíbrio e tenta se recuperar.
- **Corrida sem ciclo:** pernas, braços, tronco e cabeça coordenados, com preparação antes da arrancada.
- **Expressão neutra em momento de emoção:** medo, raiva, surpresa e esforço aparecem no rosto e na postura.

## 7. Efeitos sonoros
Todo impacto tem três camadas:
- **peso**, um grave;
- **material**, o metal ou plástico do que bate;
- **cauda**, o eco ou reverb.

Também entram:
- passos pesados no chão;
- **sons que preparam cada golpe** (ruído que sobe antes do impacto);
- trilha de tensão (ostinato, tambores, batimento cardíaco no escuro) que **para** nos momentos de choque.

## 8. HUD
- Barras de vida no topo, sempre visíveis. Elas **só caem quando um golpe conecta**, junto com o impacto.
- Ícones dos personagens e porcentagem em número.
- Relógio e outros contadores (energia etc.) fora da área coberta pela interface do Shorts (entre y 360 e 1420).

## 9. Como trabalhamos
- **Por etapas, com aprovação:** roteiro → design → teste curto → vídeo completo.
- **Poucos tokens:** respostas diretas, sem rodeio.
- Antes de entregar: **folha de quadros para inspeção** e conferência da duração e do volume.
- **Nunca apagar ou sobrescrever** uma versão que funciona: cada versão nova ganha número novo (v4, v5, v6…).
- Nada de comandos destrutivos no git. Tudo vai com commit e push no branch do projeto.
- Arte e programação separadas: o motor `motor2d` anima PNGs fornecidos, e os movimentos ficam no JSON da cena.
- **Nunca reinstalar** as skills de pixel art que foram removidas.
