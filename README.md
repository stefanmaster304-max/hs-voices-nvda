# HS Voices para NVDA

Complemento do NVDA com as vozes abertas em português do projeto HS Voices,
tudo embutido num pacote só: **Beatriz combinada/enriquecida** (principal, nova versão combinada com corpus enriquecido), **Letícia**, **Rafael**, **Fábio**, **John** (a voz do próprio desenvolvedor Jardel) **Julie** e as novas vozes **Alice**, **Ana** e **Sara** desenvolvidas por nós (HTS), idioma pt-BR e o
motor RHVoice (DLL x86 e x64, para NVDA antigo e novo).

- Ajustes nos próprios ajustes de voz do NVDA: voz, velocidade, tom, volume
  e **pausas** (porcentagem do normal, já encurtadas por padrão em 54% —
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
RHVoice (Olga Yakovleva e equipe), Luna/LuaNovaDataset (MIT),
Letícia-F123 (Olga Yakovleva e Fernando H. F. Botelho, CC BY-SA 4.0) e
Beatriz, Rafael e Fábio (corpus sintético Kokoro pt-BR Canora, Apache-2.0), John (voz do desenvolvedor Jardel, adaptada a partir do Rafael), Julie (voz de uma amiga do Jardel, autorizada por ela, treinada pela equipe HS Voices) e Alice, Ana e Sara (novas vozes desenvolvidas pela equipe HS Voices, derivadas da Letícia-F123, CC BY-SA 4.0, créditos a Olga Yakovleva e Fernando H. F. Botelho).
