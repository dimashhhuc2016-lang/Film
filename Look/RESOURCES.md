# THE LAST OATH • Ведомость Look Development

Проверка 16.12.2026. Число текстур GLB и glTF определено по массиву images, наличие скелета по skins. Для OBJ отдельно проверены файлы привязки и заголовки лицензий. Скачать объект по ссылке можно без покупки. Бесплатное скачивание не означает разрешения на коммерческий фильм.

## Подключено

|Ресурс и прямая ссылка|Права|Комплект и скелет|Пригодность|
|---|---|---|---|
|MakeHuman Community [HM08](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/3dobjs/base.obj) и [морф взрослого лица](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/targets/macrodetails/caucasian-male-young.target)|В заголовках обоих файлов [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), допускается коммерческая переработка без обязательной атрибуции|OBJ с UV, TARGET с дельтами. Скелета и текстур в этих двух файлах нет. Из группы body оставлена область головы и шеи|Подходит для проверки непрерывности кожи и посадки глаз на 114 и 192. Не скан, для 32 нужны реальные веки, ресницы и микродетали|
|MakeHuman Community [High Poly Eyes](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/eyes/high-poly/high-poly.obj), [привязка](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/eyes/high-poly/high-poly.mhclo), [материал](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/eyes/materials/brown.mhmat), [радужка](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/eyes/materials/brown_eye.png)|CC0 по заголовкам модели, привязки и материала, в котором указана карта|OBJ, MHCLO, MHMAT, RGBA PNG 1024² на пару глаз. Скелета нет. Используются исходные Gaze|Применимы на среднем плане. Плоская детализация радужки и отсутствие слёзного мениска заметны на 32|
|MakeHuman [веса](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/rigs/default_weights.mhw) и [описание скелета](https://raw.githubusercontent.com/makehumancommunity/makehuman/master/makehuman/data/rigs/default.mhskel)|В файле весов указана CC0|MHW и MHSKEL, JSON. Отдельная скелетная система без карт. Взяты только четыре группы orbicularis из MHW, сохранены в lids.json|Помогают перенести фазу смыкания на новую топологию. Полный скелет не импортирован, необходима отдельная проверка мимики|

## Дополнительный свет для проб

|Ресурс|Права|Формат|Назначение|
|---|---|---|---|
|[Moonless Golf](https://polyhaven.com/a/moonless_golf) · [скачать](https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/textures/equirectangular/moonless_golf_1k.hdr)|[Poly Haven CC0](https://polyhaven.com/license)|Radiance HDR 1024 × 512, одна панорама, без рига|Холодный ночной заполняющий свет. Для видимого фона крупного плана разрешения мало|
|[Venice Sunset](https://polyhaven.com/a/venice_sunset) · [скачать](https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/textures/equirectangular/venice_sunset_1k.hdr)|Poly Haven CC0|Radiance HDR 1024 × 512, без рига|Проверка цветового отклика металла в контровом свете. Город в отражении не соответствует сеттингу|

Обе панорамы получены из примеров Three.js и сохранены в assets для отдельных проб. В пяти кадрах они выключены. Прямой доступ к каталогу Poly Haven заблокирован, лицензионная страница в этой сессии не перепроверена.

## Проверены и исключены

|Источник|Лицензия и ограничения|Формат, риг, текстуры|Вывод|
|---|---|---|---|
|[Lee Perry-Smith](https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/models/gltf/LeePerrySmith/LeePerrySmith.glb) · [цвет](https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/models/gltf/LeePerrySmith/Map-COL.jpg) · [рельеф](https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/models/gltf/LeePerrySmith/Infinite-Level_02_Disp_NoSmoothUV-4096.jpg)|Условия конкретной копии и права на использование внешности в фильме подтвердить не удалось. Не включён|GLB, без скелета, внешние JPG цвета, нормалей и отражения 1K, рельеф 4K|Закрытые веки. Для выбранного ракурса потребуется ретопология|
|[MakeHuman Data 0.0.2](https://registry.npmjs.org/makehuman-data/-/makehuman-data-0.0.2.tgz) · middleage_caucasian_male|В package.json указана ссылка на старые условия MakeHuman, нет отдельного подтверждения для этой карты|Архив TGZ, проверена PNG diffuse 512², риг к текстуре не относится|Разрешения мало даже для 114|
|[Dragon Attenuation](https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/DragonAttenuation/glTF-Binary/DragonAttenuation.glb) · [права](https://github.com/KhronosGroup/glTF-Sample-Assets/blob/main/LICENSES/LicenseRef-Stanford-Graphics.txt)|Stanford Graphics Library, исследования и ограниченная публикация с указанием авторства, коммерческое использование только с разрешением|GLB, 0 skins, 2 изображения в сцене с фоном, нет полного комплекта карт живого существа|Статичный скан скульптуры. Для подвижной пасти и глаз не подходит|
|[Damaged Helmet](https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/DamagedHelmet/glTF-Binary/DamagedHelmet.glb) · [права](https://github.com/KhronosGroup/glTF-Sample-Assets/blob/main/Models/DamagedHelmet/README.md)|Оригинал theblueturtle_ CC BY-NC 4.0, конверсия ctxwing CC BY 4.0. Ограничение NC сохраняется|GLB, без скелета, 5 карт|Научно-фантастический дизайн и неподходящие права|
|[Flight Helmet](https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/FlightHelmet/glTF/FlightHelmet.gltf) · [комплект](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/FlightHelmet/glTF)|CC0|glTF, внешний BIN, 15 изображений, без скелета|Детализированная авиационная модель. Полезна как эталон кожи и металла, исторически не подходит|
|[Sponza](https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/Sponza/glTF/Sponza.gltf) · [комплект](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/Sponza/glTF)|Crytek, CRYENGINE Limited License, разрешение на перенос в этот фильм не подтверждено|glTF, 69 изображений, без скелета|Архитектурный двор, отсутствуют нужные разрушения|
|[Lantern](https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/Lantern/glTF-Binary/Lantern.glb) · [права](https://github.com/KhronosGroup/glTF-Sample-Assets/blob/main/Models/Lantern/README.md)|Microsoft и Frank Galligan, CC0|GLB, 4 карты, без скелета|Фоновый реквизит. Не решает задачу горящих балок и объёмного света|

## Предоставить вручную

1. **32 и 114.** Лицензированный скан взрослого актёра с открытыми глазами, разрешением на использование внешности, отдельными влажными оболочками, радужками, ресницами и бровями, морфами взгляда и смыкания век. Карты цвета без запечённого света, roughness, normal и displacement не ниже 4K для области лица, желательно 8K.
2. **114 и 192.** Исторический закрытый шлем с внутренней поверхностью и отдельным забралом, кираса, наплечники, кольчужный ворот, кожа и ткань. Нужны UV и PBR-карты износа. Жёсткие детали можно передать без скелета.
3. **269 и 330.** Скульпт дракона с подвижными глазами и челюстью, шеей, зубами, ноздрями, чешуёй и внутренней поверхностью пасти. Отдельные карты для эмиссии и шрамов. Желательна нейтральная поза рига.
4. **192–330.** Сканы разрушенной каменной кладки, обугленных балок, объёмные кэши OpenVDB с density, temperature и flame. Для окончательной отделки отражающей поверхности нужна карта направленных микроцарапин и шероховатости.

Предпочтительно BLEND 4.3 с упакованными картами, USD или FBX с отдельной папкой текстур. Приложите источник, лицензию и требования к титрам. Для кэшей укажите привязку к 24 кадрам/с. Дополнительные размеры приведены в ASSETS.md. Доступ к Sketchfab, Blender Studio, ambientCG и API Poly Haven в этой сети вернул HTTP 403. Отсутствие подходящей находки в проверенных источниках не исключает других бесплатных вариантов.
