# HS Voices para NVDA

Complemento do NVDA com as vozes abertas em português do projeto HS Voices,
tudo embutido num pacote só: **Alice** (principal e padrão, voz nova de
treinamento direto desenvolvida pela equipe), **Sara** e **Elisa**
(vozes novas de treinamento direto da equipe), **Julie** (voz
de uma amiga da equipe, que autorizou o uso, treinamento direto),
**Anne** (voz nova de treinamento direto da equipe), **Luna** (a primeira
voz do HS Voices, de volta com modelo novo de treinamento direto a partir
do LuaNovaDataset, MIT), **Helena**, **Clara**, **Marta**, **Enzo** e **Gabriel** (vozes novas de
treinamento direto da equipe) e **Letícia** (HTS),
idioma pt-BR e o motor RHVoice (DLL x86 e x64, para NVDA antigo e
novo). Desde a versão 0.39 (2027-01-02) o complemento traz somente
essas doze vozes.

- Ajustes nos próprios ajustes de voz do NVDA: voz, velocidade, tom, volume
  e **pausas** (porcentagem do normal, já encurtadas por padrão em 47% —
  encurta só os silêncios, sem mexer no jeito de falar).
- Sem dicionário padrão: o dicionário é do usuário, igual ao aplicativo
  Android. No menu Ferramentas → HS Voices → Meu dicionário dá para
  adicionar, editar e remover entradas e importar/exportar arquivos .hs;
  o dicionário fica na pasta de configuração do NVDA e atualizações do
  complemento nunca o apagam.
- Verificação automática de atualização pelo GitHub, uma vez por dia, com
  oferta de baixar e instalar a nova versão, e botão manual em
  Ferramentas → HS Voices → Verificar atualizações.

## Instalar

Baixe o arquivo `.nvda-addon` da release mais recente e abra com o NVDA.
Depois, em NVDA → Preferências → Configurações → Voz, escolha o
sintetizador **HS Voices**.

## Compilar

O GitHub Actions compila a DLL (x86 + x64) a partir do RHVoice com o patch
de pausas do HS Voices e empacota o `.nvda-addon` com as vozes vindas do
repositório do aplicativo Android. Tags `v*` publicam release.

## Licenças

GPL-3.0-or-later. Créditos completos em [CREDITOS.md](CREDITOS.md):
RHVoice (Olga Yakovleva e equipe), Letícia-F123 (Olga Yakovleva e
Fernando H. F. Botelho, CC BY-SA 4.0), Alice, Sara, Elisa, Anne, Helena, Clara, Marta, Enzo e Gabriel
(treinamento direto
da equipe HS Voices, sem base Letícia-F123), Julie (voz
autorizada de uma amiga da equipe, treinamento direto) e Luna
(treinamento direto a partir do LuaNovaDataset, de oProfM, MIT).