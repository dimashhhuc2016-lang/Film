# Бесплатная поставка • 03

Нулевой дополнительный бюджет. Допустимы только бесплатные загрузки с условиями, разрешающими предполагаемые использование и переработку. Лицензия на показ рендера не всегда даёт право распространять модель в Git. Запрещены покупки, платные API, Meshy, платные генераторы и плагины. Если на странице предлагается только покупка, пропустить ресурс.

## Аудит по запросу

По всем восьми страницам и пяти публичным адресам метаданных в [urls.txt](urls.txt) сетевой шлюз дважды вернул HTTP 403 на этапе CONNECT. Это ограничение среды. Оно ничего не говорит о цене, наличии файла или правах. Ни один файл из этого списка не добавлен в сцену. В том числе название «rigged» не подтверждает наличие рабочего скелета. В колонке поставки указаны запрошенные форматы и имена для локального переименования, не подтверждённое содержимое сайтов.

|Ссылка на страницу источника|Локальная поставка в Delivery/|Что проверить после получения|
|---|---|---|
|[Zagmatorah — An Ancient Dragon](https://sketchfab.com/3d-models/zagmatorah-an-ancient-dragon-19ad6f2e9d384159a6f686115aebf7a0) · [метаданные](https://api.sketchfab.com/v3/models/19ad6f2e9d384159a6f686115aebf7a0)|Dragon/Zagmatorah.glb либо исходный FBX с textures|Первый кандидат для силуэта. Проверить рога в три четверти, отдельные зубы, глаза, полость пасти и свободу раскрытия челюсти.|
|[Black Dragon — Rigged and Game Ready](https://sketchfab.com/3d-models/black-dragon-rigged-and-game-ready-0c5699c4e4e849299168d4d4d8eef963) · [метаданные](https://api.sketchfab.com/v3/models/0c5699c4e4e849299168d4d4d8eef963)|Dragon/BlackDragon.glb либо FBX|Второй кандидат. Проверить jaw, neck, eyes, фактические веса, качество на видимой стороне морды и крупные полигоны у зубов.|
|[Blend Swap 9182](https://blendswap.com/blend/9182)|Dragon/BlendSwap9182.blend и внешние карты|Проверить даже соответствие названия и объекта. Открывать в отдельном процессе без автозапуска скриптов. Проверить старые материалы, риг и права на вложенные карты.|
|[Artec 3D Knight Helmet](https://www.artec3d.com/3d-models/knight-helmet)|Helmet/KnightHelmet.obj, KnightHelmet.mtl и textures/ либо GLB|Проверить право на изменение и экспорт в фильм, масштаб скана, внутренние поверхности, сквозную прорезь, блики в albedo. Жёсткая модель не требует рига.|
|[Metal Plate 02](https://polyhaven.com/a/metal_plate_02) · [файлы](https://api.polyhaven.com/files/metal_plate_02)|Maps/metal_plate_02/|Для крупных участков стали. Проверить реальный масштаб и отсутствие запечённого света.|
|[Rusty Iron 02](https://polyhaven.com/a/rusty_iron_02) · [файлы](https://api.polyhaven.com/files/rusty_iron_02)|Maps/rusty_iron_02/|Кандидат на маску коррозии по краям. Не закрывать всю поверхность металла ржавчиной.|
|[Cast Iron Sheet](https://polyhaven.com/a/cast_iron_sheet) · [файлы](https://api.polyhaven.com/files/cast_iron_sheet)|Maps/cast_iron_sheet/|Проверить рельеф на накладках и тёмных креплениях. Слишком грубый рельеф испортит центральное отражение.|
|[ambientCG](https://ambientcg.com/) · [лицензия](https://ambientcg.com/index.php#license)|Maps/ambientCG/ с оригинальным идентификатором набора|Дана главная страница, конкретный набор не выбран. Искать только свободные материалы мокрой стали, кожи и камня с подтверждённой лицензией.|

У Sketchfab, Blend Swap и Artec применимые условия не установлены. Для Poly Haven и ambientCG общая заявленная модель распространения ассетов — CC0, но необходимо удостовериться, что конкретные файлы доступны именно у правообладателя и под этой лицензией. [Условия Poly Haven](https://polyhaven.com/license). Не обходить авторизацию, лицензии и ограничения. Скрипт probe.py выводит доступные открытые метаданные и опубликованные ссылки Poly Haven, если сеть позволяет. Он не покупает, не загружает модели и не подтверждает права.

## Что нужно передать

Достаточно одного подходящего дракона, одного шлема и свободных наборов карт. Приоритет — дракон с ригом и детальной полостью пасти. Имена могут отличаться, если сохранена структура связей с текстурами.

* Для каждого материала — BaseColor.png (sRGB), Roughness.png, NormalGL.png, Metallic.png при наличии, Height.exr и AO.png при наличии (Non-Color). Предпочтительны 4K и выше, для макроплана 8K при реальной детализации. Для встроенных GLB не дублировать карты. Для ORM проверить каналы R — AO, G — Roughness, B — Metallic.
* Для каждого ассета — LICENSE.txt с точным текстом или копией разрешения, SOURCE.txt с автором, постоянным URL, датой получения, условиями атрибуции и сведениями о возможности распространения исходников. При CC BY сохранить имя автора, ссылку на работу и лицензию, перечислить изменения. Ограничения NC, ND и неопределённые права в текущую сборку не допускаются.
* Если ни один вариант не разрешён, оставить существующую сцену. Не загружать ключи, содержимое аккаунтов, файлы cookie или временные приватные ссылки в Git.

## Фактически импортировано

Восемь файлов деформации HM08 из MakeHuman Community. Формат TARGET содержит смещения вершин. Карт и скелета в этих файлах нет. В заголовке каждого явно указана [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Оригинальные заголовки с указанием авторов сохранены. Файлы применены к существующей сетке, сторонние модели головы и доспехов в эту итерацию не добавлялись.

* [eyebrows-angle-down.target](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/targets/eyebrows/eyebrows-angle-down.target)
* [eyebrows-trans-down.target](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/targets/eyebrows/eyebrows-trans-down.target)
* [l-eye-height1-decr.target](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/targets/eyes/l-eye-height1-decr.target)
* [l-eye-height2-decr.target](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/targets/eyes/l-eye-height2-decr.target)
* [l-eye-height3-decr.target](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/targets/eyes/l-eye-height3-decr.target)
* [r-eye-height1-decr.target](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/targets/eyes/r-eye-height1-decr.target)
* [r-eye-height2-decr.target](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/targets/eyes/r-eye-height2-decr.target)
* [r-eye-height3-decr.target](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/targets/eyes/r-eye-height3-decr.target)
