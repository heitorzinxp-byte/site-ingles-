# Estúdio 2.5D

Área de produção de animação dentro do site (rota `/studio`, protegida pelo mesmo login do curso). O curso de inglês continua igual; o estúdio é uma seção nova, com tema escuro próprio (`src/features/studio/studio.css`), que só vale dentro dela.

## 1. Skills e plugins

| O quê | Onde | Estado |
|---|---|---|
| `spine-animation` (zxzAndyMAC/Spine-SKILL) | `.claude/skills/spine-animation/` no projeto: `SKILL.md`, `references/`, `agents/` | Instalada e revisada (só instruções e links para a documentação oficial do Spine) |
| `comfy-cloud` (Comfy-Org/comfy-skills) | Plugin do Claude Code | **Falta você instalar e entrar na conta** (comandos abaixo). O servidor MCP é `https://cloud.comfy.org/mcp` |
| `blender-agent-skills` (EL4CTEO/blender-skills) | Plugin do Claude Code | **Não instalado**: precisa do Blender 5.2 LTS+, que não existe neste ambiente |
| `spine-animation-ai` (GenielabsOpenSource) | — | **Não instalado, opcional**: licença PolyForm Noncommercial 1.0.0, Python e chave Gemini |
| `anatomy` | `~/.claude/skills/anatomy` | Mantida. É para ilustração técnica isométrica (os objetos dos episódios), não para rigar personagens |

O registro automático do plugin Comfy nas configurações do projeto (`.claude/settings.json`) foi bloqueado pela política de permissões desta sessão. Por isso a instalação é manual.

### Comandos que você precisa rodar no Claude Code

Comfy Cloud (gera imagem, vídeo, personagem consistente, remove fundo, upscale, 3D, busca de modelos e templates):

```
/plugin marketplace add Comfy-Org/comfy-skills
/plugin install comfy-cloud@comfy-skills
/mcp
```

No `/mcp`, escolha `comfy-cloud` e faça o login (OAuth) na sua conta Comfy. **Cada geração gasta créditos**: peça explicitamente quando quiser gerar.

Blender (só depois de instalar o Blender 5.2+ no seu computador):

```
/plugin marketplace add EL4CTEO/blender-skills
/plugin install blender-agent-skills@blender-agent-skills
```

Spine (já instalada; para reinstalar ou atualizar):

```bash
npx skills add zxzAndyMAC/Spine-SKILL --skill spine-animation --agent claude-code
```

## 2. Software externo

- **Spine Editor 4.3** (Essential ou Professional), no seu computador. Os runtimes do Spine, incluindo o player web usado aqui (`@esotericsoftware/spine-player` 4.3.13), exigem licença do editor. Exportações 4.2 ou anteriores não abrem no player 4.3.
- **Blender 5.2 LTS+**, no seu computador, para tomadas especiais com câmera, profundidade e luz.
- **Comfy Cloud**: conta e créditos.
- O site em si (Next.js na Vercel) não roda nenhum desses programas. Ele toca o que eles exportam.

## 3. Autenticação e variáveis de ambiente

| Variável | Onde | Para quê |
|---|---|---|
| `GEMINI_API_KEY` | só no servidor (Vercel → Environment Variables) | Opcional: pipeline spine-animation-ai. O site só confere se ela existe e nunca mostra o valor |
| `BLENDER_PATH` | só no servidor | Opcional: caminho do executável, se um dia o estúdio rodar numa máquina com Blender |

Nenhuma chave vai para o front-end nem para o repositório. O login do Comfy fica no Claude Code (OAuth), não no site.

## 4. Onde ficam os dados

Arquivos enviados, personagens criados, projetos de animação e cutscenes ficam **no IndexedDB do navegador** (`estudio-2.5d`). Ficam no aparelho e funcionam offline, mas não sincronizam entre aparelhos. Limpar os dados do site apaga tudo: exporte o que for importante. Levar isso para o Supabase (Storage + tabelas) é o próximo passo natural se você quiser usar em mais de um aparelho.

A arte que já existe no projeto (`public/characters/`) aparece em todo lugar, mas nunca é alterada pelo estúdio.

## 5. Personagens e referências

- **Elenco dos episódios:** as poses vêm de `scripts/station/poses.json` (195 poses), separadas em turnaround, expressões e poses-chave.
- **Personagens de referência do estúdio:** masculino (camisa 00, destaque ciano) e feminina (rosa vermelha, destaque vermelho). As imagens originais **não estão no projeto**. Coloque-as em `public/reference-assets/masculino-00/` e `public/reference-assets/feminina-rosa/`, ou envie pela página do personagem. Nada foi inventado nem baixado da internet.
- **A referência original nunca é substituída.** Remover o fundo, exportar quadros e qualquer resultado de IA viram **variações** (`derivedFrom`), ao lado da original.
- **Partes do corpo** (para o rig): um PNG transparente por parte, nomeado pela lista da aba "Partes do corpo".
- **Comparar identidade:** lado a lado, sobreposição com mistura ou diferença.

## 6. Tipos de animação

| Tipo | O quê | Ferramenta | O site faz |
|---|---|---|---|
| A | Cena ilustrada com movimento sutil | canvas no navegador | Keyframes, respiração, balanço, zoom de câmera, exporta WebM/PNG/JSON |
| B | Cena 2.5D com parallax | canvas no navegador | Camadas com profundidade (0 fundo, 1 frente), câmera move as camadas em velocidades diferentes |
| C | Esquelética (Spine) | Spine Editor + player web | Toca a exportação, mostra os ossos, lista as animações |
| D | Sequência curta por IA | Comfy Cloud pelo Claude Code | Revisa o vídeo (velocidade, quadro a quadro). **Não gera no site** |
| E | Cinematográfica com Blender | Blender 5.2+ | Revisa o render. **Não renderiza no site** |

Atalhos da timeline: espaço toca/pausa e as setas andam um quadro. "Comparar poses" mostra a pose 4 quadros antes e depois (onion skin).

## 7. Cutscenes

Só momentos importantes viram animação completa. O estúdio classifica a descrição da ação e diz o porquê: salto, abraço, luta, entrada, revelação, comemoração, corrida, queda, emoção forte ou interação física. A decisão final é sua.

O fluxo tem 10 passos: episódio → cena → personagens → análise → poses-chave (storyboard) → decupagem (momentos com quadros e princípios de animação) → rig ou referência de movimento (cria o projeto do tipo certo) → gerar → revisar o vídeo → aprovar e exportar.

## 8. Formatos de exportação

- **WebM** (VP9/VP8) gravado do canvas em tempo real, tipos A e B.
- **PNG** do quadro atual.
- **JSON** do projeto de animação (keyframes, camadas, câmera).
- **Pacote JSON da cutscene** (decupagem, câmera, lista de arquivos).
- Tudo o que é exportado também fica em Arquivos, categoria "Exportação".

## 9. Limitações conhecidas

- Nenhuma geração de imagem ou vídeo acontece no site: o Comfy Cloud não tem integração do lado do servidor configurada, e os botões de gerar aparecem desativados com o motivo.
- A remoção de fundo do site funciona para fundo liso (branco ou cor única). Fundos complexos pedem o `remove-background` do Comfy ou o `scripts/cut_poses.py` (rembg).
- O WebM é gravado em tempo real: um projeto de 10s leva 10s para exportar. O Safari pode não exportar WebM.
- O rig não é criado automaticamente a partir de uma imagem: isso exige o Spine Editor com a arte separada, ou o pipeline spine-animation-ai (opcional e com restrição de licença).
- Os dados do estúdio ficam em um único navegador (veja a seção 4).
