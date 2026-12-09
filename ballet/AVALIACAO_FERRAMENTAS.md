# Balé — avaliação de ferramentas e rascunhos (exploração 1)

Status: **rascunhos**, não definitivos. Nada de rig definitivo, nenhum arquivo do sistema de animação foi alterado.

## O que foi feito
- Quadros extraídos dos vídeos Nightmare v5/v6 e folha `elenco_v6` (em `rascunhos/referencias_canal/`) para calibrar o acabamento: ~140×200 px lógicos, contorno 1 px, rampas com desvio de matiz, juntas aparentes.
- Biblioteca mínima `rascunhos/codigo/pxlib.py` (máscara por peça, sombreamento por forma deslocada, contorno automático de 1 px).
- 4 rodadas de revisão visual de Funtime Foxy e Ballora (`rodada1..4*.png`).

## Rodadas
1. Frente. Formas geométricas, sem focinho, tutu em laje, cabelo "capacete".
2. Focinho e tufos de bochecha, orelhas curvas, cauda fofa; tutu em camadas, pontas, rosto. Faltavam gancho legível e *port de bras*.
3. Gancho erguido, braços arredondados, mechas sem pompom, **perfis**.
4. Gancho curto e grosso, focinho separado do crânio, rosto de perfil da Ballora.

## Pendências de fidelidade (precisam das imagens de referência do usuário)
Nenhuma imagem de referência dos personagens foi recebida. Cores, chapéu pirata da Foxy, cor dos olhos, penteado e vestido da Ballora foram desenhados de memória e **podem divergir dos jogos**. Conferir contra as referências antes de qualquer decomposição.

## PixelLab (API/MCP)
- Acessível (REST `/v2` e MCP `/mcp`), mas **toda chamada autenticada retornou 401 "Invalid API token"**, inclusive após cadastro de nova credencial pelo formulário seguro. Nenhuma imagem foi gerada; **não há comparação de qualidade medida**.
- O que a documentação indica (não verificado na prática): personagens com 4/8 direções (`create_character`), animação por esqueleto (`animate_with_skeleton_v3`, `estimate_skeleton`), edição e limpeza de pixel art. Saída = sprite completo por direção, não peças separadas; tamanho de canvas limitado.

## Código (Pillow) — resultado medido
- Prós: contorno/paleta idênticos ao canal; **peças separadas por construção** (cada parte já é uma máscara, pronta para rig com pivôs); controle total de poses, expressões e consistência entre vistas.
- Contras: perfis exigem redesenho manual por vista (consistência é trabalho do artista, não automática); rosto/cabelo orgânicos pedem várias rodadas.

## Recomendação provisória
Pillow como ferramenta de produção definitiva (único caminho que entrega peças separadas, no padrão do canal). PixelLab só como apoio de referência de pose, **se** o token passar a funcionar, e só depois de um teste real.
