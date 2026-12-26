# Jak přispět

Díky, že chcete pomoct. Je to hobby projekt, takže na issues a PR odpovídám, když se k nim dostanu, někdy i za pár týdnů.

- **Chyba nebo nápad:** založte [issue](https://github.com/lunashirley/rodokmen-matrika/issues/new/choose). Kód psát nemusíte.
- **Zkušenost s archivem** (změnil se portál, přibyl limit, něco se čte jinak): issue je skvělé místo. Platí-li i pro původní
  skill, dejte prosím vědět i [Jindřichovi](https://github.com/sarsonj/rodokmen-skill/issues).
- **Větší změna:** nejdřív ji prosím popište v issue, ať neděláte něco, co sem nepůjde přijmout.
- **Bezpečnost a soukromí:** soukromou cestou podle [SECURITY.md](SECURITY.md).

## Než pošlete PR
1. Nikdy nepřidávejte údaje skutečné rodiny. Na ukázky a testy je tu vymyšlená rodina Novákových.
2. Nástroje, které chodí na web archivu, musí jít přes brzdu `skills/rodokmen/tools/slusne.py`.
3. Spusťte testy: `python -I -X utf8 tests/run_all.py`
4. U převzatého kódu nebo textu uveďte zdroj a licenci. Vaše úprava vyjde pod [MIT](LICENSE).
