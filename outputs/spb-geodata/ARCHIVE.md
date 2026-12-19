# Архив слоёв

В [layers](layers/) лежит по одной актуальной версии каждого слоя и его стиля. [Рабочие копии](CURRENT.md) совпадают с ними побайтно. Прежние версии доступны по ссылкам в таблице и в [машиночитаемом реестре](reports/layer-archive.json).

## Как получить прежний файл

Из корня репозитория с полной историей Git выполните нужную команду. Если история обрезана, сначала загрузите её через `git fetch --unshallow origin`.

```text
python work/restore_layer.py --list
python work/restore_layer.py --check
python work/restore_layer.py residential-sections__spb-center__v1.5.0.geojson
```

Первая команда показывает имена файлов, вторая сверяет размеры и SHA-256 всех версий, третья извлекает указанный файл в локальную папку `outputs/spb-geodata/archive-local/`. Существующие файлы с другим содержимым защищены от перезаписи. Для запуска старых скриптов с путями того периода можно открыть прежний снимок отдельно через `git worktree add --detach ../kigs-history 43ae16697a980920fd3be83ee2b6863ec60218f7`.

## Порядок обновления

1. Сверить прежние файлы в `current/` и `layers/` с реестром и между собой. Сначала сохранить ручные правки отдельно.
2. Перед удалением прежней версии проверить её побайтно в коммите из истории удалённой ветки main. Записать путь, коммит, ссылку, размер и SHA-256 в реестр и таблицу ниже. Обновить ссылки в документации.
3. Если подтверждённой копии в GitHub нет, сохранить файл локально в `archive-local/<дата>/`, проверить SHA-256 и отметить локальное хранение в каталоге. Эта папка исключена из Git и требует отдельной резервной копии.
4. Одновременно обновить обе актуальные копии, стили, CURRENT.md, CATALOG.md и CHANGELOG.md. Сверить хеши и ссылки. Исходники сохранять в originals.

## Снимок от 20 декабря 2026 года

Из рабочих папок выведены 37 файлов общим объёмом 221 110 706 байт. Включены два снятых с использования слоя, buildings и residential-frontage. Все файлы сверены с [коммитом 43ae166](https://github.com/Evan-Ok/kigs/tree/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers). История Git занимает место в `.git` даже после удаления старых файлов из рабочей папки.

| Файл в истории GitHub | Байт | SHA-256 |
|---|---:|---|
| [buildings-enriched__spb-center__v1.0.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/buildings-enriched__spb-center__v1.0.0.geojson) | 25716180 | `247099fdf6a754d80838148ceed60203f5e76093b3e78d998ceecaca26a2855a` |
| [buildings-enriched__spb-center__v2.0.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/buildings-enriched__spb-center__v2.0.0.geojson) | 6709430 | `9a162d5ba3f4d173214add3de2b502934d6789a464f5b41dd0c47667eb18ef85` |
| [buildings-enriched__spb-center__v3.0.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/buildings-enriched__spb-center__v3.0.0.geojson) | 6180767 | `a31c3ab9937fc7bc400636c57022a8620729ebf028ab5d4ef6339dfd80e2e5ef` |
| [buildings-enriched__spb-center__v3.0.1.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/buildings-enriched__spb-center__v3.0.1.geojson) | 6179926 | `ab9f83f77fb9d76372599ba77ed2ec88c04e9f5f49c1babfd08d1f4fd57a7b12` |
| [buildings-enriched__spb-center__v3.0.2.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/buildings-enriched__spb-center__v3.0.2.geojson) | 6180079 | `64e4097d8e2bb04dc24bf994b2a70e12f0517794071d13d10f85e3ab13366686` |
| [buildings-enriched__spb-center__v3.0.3.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/buildings-enriched__spb-center__v3.0.3.geojson) | 6180224 | `36f2023d38db2dd77859e5860751f23d3fd4a511e8cd6d068837546915ae1897` |
| [buildings-enriched__spb-center__v3.0.4.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/buildings-enriched__spb-center__v3.0.4.geojson) | 6180452 | `40d4b466a6408ef816afee27d92417b5f23eb6f7dccc41d33336adacc7f40a6c` |
| [buildings-enriched__spb-center__v3.1.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/buildings-enriched__spb-center__v3.1.0.geojson) | 6345658 | `fd0910e72a2df734522057a9a9edac2e43d96e1236fecda38c5c304975e20c3a` |
| [buildings__spb-center__v1.0.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/buildings__spb-center__v1.0.0.geojson) | 4634878 | `01ac5203c2a919881f0bd36387ef8f60ccb67af558249351c53bb17a29062f90` |
| [courtyard-areas__spb-center__v1.0.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/courtyard-areas__spb-center__v1.0.0.geojson) | 7576251 | `308309ce0b209ee4bcf08cacb87aee27d3af8bf66d58d191995123b35412ef4e` |
| [courtyard-areas__spb-center__v1.1.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/courtyard-areas__spb-center__v1.1.0.geojson) | 33735414 | `1fb5efa7ae18cbe212fd17b48e46cd00e0a54d2a58745051d451b39b1b5a9051` |
| [courtyard-areas__spb-center__v1.2.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/courtyard-areas__spb-center__v1.2.0.geojson) | 33744008 | `bc8cab39e74bbb7775559a12706c081f164e4ce4798a927bd2b609cb38a8d9f6` |
| [courtyard-areas__spb-center__v2.0.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/courtyard-areas__spb-center__v2.0.0.geojson) | 31830087 | `fcfd7aa5bcf0d8850a6a93318f453db761a19db1e7dfd4d2048c61a9dbbec87c` |
| [courtyard-morphology__spb-center__v1.0.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/courtyard-morphology__spb-center__v1.0.0.geojson) | 11824674 | `5a00e158bd1c895fe88e1ec491359adef067d4b40dccc14467651f0e105ff528` |
| [courtyard-morphology__spb-center__v1.0.0.qml](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/courtyard-morphology__spb-center__v1.0.0.qml) | 37741 | `ae7c0b643a49e4507aec6dbe7a4302d82819f09a9e94f3663fa58a1e024419c0` |
| [opening-hours__spb__v1.0.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/opening-hours__spb__v1.0.0.geojson) | 3288040 | `0c9811dd8a7009d46b2e39706556fd5debca6141f352bb406d6cc5859bb2f122` |
| [poi-nextgis__spb-center-plus-1km__v1.0.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/poi-nextgis__spb-center-plus-1km__v1.0.0.geojson) | 8226146 | `467b67af39e964420bad41cf3800ff3a246067fe14dc5b1ae03d368f39368bbc` |
| [pzz-zones__spb-center__v1.0.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/pzz-zones__spb-center__v1.0.0.geojson) | 1382885 | `d137d1d6f9491941863108a0e20a2be85f860f75686cfc81a0ccbc60c00adcbe` |
| [residential-continuous__spb-center__v1.0.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-continuous__spb-center__v1.0.0.geojson) | 165938 | `673623b4e5d5a50cfaf45cdd06333827445391956cb87282973c9aba3992cc5c` |
| [residential-continuous__spb-center__v1.1.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-continuous__spb-center__v1.1.0.geojson) | 163248 | `e5d3f3940be74f11f80034b89d704dc3252195c96d34f227ddfedc8d4bb33c43` |
| [residential-continuous__spb-center__v1.2.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-continuous__spb-center__v1.2.0.geojson) | 154240 | `6a36d43a5e73829aee4b8877a4a4cca97f56196ae422e255496286ae3bbd0019` |
| [residential-continuous__spb-center__v1.2.1.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-continuous__spb-center__v1.2.1.geojson) | 138577 | `afca43a738ad7d0d2c3f3a9375ea33bfc1bfd18d06f3c87ae29e315202474936` |
| [residential-continuous__spb-center__v1.3.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-continuous__spb-center__v1.3.0.geojson) | 148722 | `f8559f6a034db785c249c33af17a8419d74f0b3d7f98509e5d731b92700f5723` |
| [residential-continuous__spb-center__v1.4.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-continuous__spb-center__v1.4.0.geojson) | 168553 | `120fa0d654b3305abf7a80e6086e6f12390c8754cd4a224e7e66918df45609cf` |
| [residential-continuous__spb-center__v1.4.1.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-continuous__spb-center__v1.4.1.geojson) | 168007 | `d6e4dda2c98662fc4f866190ce25f9f6b0f615eb03bb42f080a22962f75e4fbc` |
| [residential-continuous__spb-center__v1.4.2.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-continuous__spb-center__v1.4.2.geojson) | 168007 | `9339c538bc05236566c52b845105d77b04c0d4b1a5169940923eeb68dc11633e` |
| [residential-continuous__spb-center__v1.4.3.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-continuous__spb-center__v1.4.3.geojson) | 168001 | `715a95718f2d1cd1f7e8019344989d9589d1344796c67e3672de087d25ed666f` |
| [residential-frontage__spb-center__v1.0.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-frontage__spb-center__v1.0.0.geojson) | 196785 | `9d94894b082d54c26ad27fa6d2a6016e35d6be931cd61ec2f94e77d8eae7e97b` |
| [residential-sections__spb-center__v1.0.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-sections__spb-center__v1.0.0.geojson) | 1019968 | `2238277c1a477f029e9739a695119a2ff21202fa4d9c1e9d62f42fa31421caff` |
| [residential-sections__spb-center__v1.1.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-sections__spb-center__v1.1.0.geojson) | 1199632 | `b5ca9db9f688946d760f3a07e213e59dda808ad8b995a72be2a8d2ec39f592b7` |
| [residential-sections__spb-center__v1.2.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-sections__spb-center__v1.2.0.geojson) | 1333879 | `4d9a5fad11b518bb358315345afc4ec132d6c4526e020a4c89f9a0343737de96` |
| [residential-sections__spb-center__v1.3.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-sections__spb-center__v1.3.0.geojson) | 1539879 | `6451a1c3d4778bb7591a8337b12922b16efa8946853d027e6b5ff1586286a0fa` |
| [residential-sections__spb-center__v1.3.1.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-sections__spb-center__v1.3.1.geojson) | 1536862 | `79c6164d7664426d98166ee93020c96b44db9ff901e85502c627a40c4783c55e` |
| [residential-sections__spb-center__v1.3.2.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-sections__spb-center__v1.3.2.geojson) | 1536132 | `a114ac018bdd18d730c99f30e6a98f1dae4530536e2dcfb66cf131c8bf3669c4` |
| [residential-sections__spb-center__v1.3.3.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-sections__spb-center__v1.3.3.geojson) | 1536069 | `ea27ae0e7d8877a1db85f2057997e72362078935d597b7b0f5e7c9e248a261ee` |
| [residential-sections__spb-center__v1.4.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-sections__spb-center__v1.4.0.geojson) | 1675560 | `73688c514ef4c70d3d6e87eb04c4675465e79b3de6badd86f8ff906e07337061` |
| [residential-sections__spb-center__v1.5.0.geojson](https://github.com/Evan-Ok/kigs/blob/43ae16697a980920fd3be83ee2b6863ec60218f7/outputs/spb-geodata/layers/residential-sections__spb-center__v1.5.0.geojson) | 2139807 | `b4aa5500a5cb2d892529955d62b52659ad7aa178543ae0ca877311cd671b0a2c` |
