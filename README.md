# iptv-curada

Playlist IPTV curada com foco em Brasil e EUA, mais os canais principais e de notícias de Argentina, Espanha, México, Itália, França, Alemanha, Inglaterra e Japão.

**Link para o TiviMate (ou outro player IPTV):**

```
https://raw.githubusercontent.com/assistantmillers-wq/iptv-curada/main/playlist.m3u
```

## Como funciona

- `channels.json`: a curadoria (grupos e canais desejados). Canais que hoje estão fora do ar ficam na lista e entram sozinhos quando voltarem a ser validados.
- `build.py`: monta a `playlist.m3u` usando os streams testados do [Famelack](https://famelack.com) (dados MIT), o iptv-org como reserva para o Japão e os canais do Pluto TV.
- `.github/workflows/atualizar.yml`: roda nos dias 1 e 16 de cada mês (e manualmente em Actions → Atualizar playlist → Run workflow).
- `relatorio.txt`: canais da lista de desejos que não entraram na última atualização.

Data sourced from Famelack (famelack.com).
