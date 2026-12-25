(() => {
  "use strict";

  const I18N = {
    ru: {
      pageTitle: "Быстрый и удобный поиск в аптеках рецептурных психотропных и наркотических препаратов (по электронным рецептам)",
      brandTitle: "Аптеки с е-рецептом",
      brandSub: "Психотропные и наркотические препараты · Украина",
      heroTitle: "Быстрый и удобный поиск в аптеках рецептурных психотропных и наркотических препаратов (по электронным рецептам)",
      heroLead:
        "Введите город или область — покажем аптеки с официальной лицензией, реальной историей отпуска за последние 90 дней, прямым телефоном и готовым текстом для отправки пациенту.",
      cityLabel: "Город, посёлок или область",
      cityPlaceholder: "Малин, Житомир, Киев, Львов...",
      drugLabel: "Препарат или действующее вещество (необязательно)",
      drugPlaceholder: "Сибазон, діазепам, Ксанакс...",
      nearMeBtn: "Рядом со мной",
      quickDrugsLabel: "Частые запросы:",
      progRetail: "Наркотические и психотропные (е-рецепт)",
      progPalliative: "Паллиативная помощь (опиоиды, «Доступні ліки»)",
      progCannabis: "Препараты на основе медицинского каннабиса",
      progAll: "Все контролируемые программы",
      activeOnlyLabel: "Только с отпуском за последние 90 дней",
      shareLinkBtn: "Ссылка для пациента",
      copyListBtn: "Скопировать список",
      viewList: "Список",
      viewMap: "На карте (Google)",
      loadMore: "Показать ещё",
      guideHeading: "Памятка для пациента перед визитом в аптеку",
      guide1Title: "Позвоните перед поездкой",
      guide1Text:
        "Лицензия даёт право продавать препарат, но наличие конкретной формы выпуска (таблетки, ампулы, пластырь и т. п.) и нужной дозировки обязательно уточняйте по телефону аптеки. При отсутствии многие аптеки заказывают лекарство со склада под ваш рецепт за 1–2 дня.",
      guide2Title: "Срок действия е-рецепта — 10 дней",
      guide2Text:
        "Электронный рецепт на наркотические и психотропные препараты действует 10 календарных дней с даты выписки. Если просрочить — понадобится новый рецепт врача.",
      guide3Title: "Что взять с собой",
      guide3Text:
        "Номер е-рецепта и 4-значный код погашения из SMS (или распечатанную памятку). Выкупить лекарство может как сам пациент, так и его родственник. Допускается частичный отпуск.",
      footerSources:
        "Источники данных: открытые реестры НСЗУ, Держлікслужби, ДРЛЗ (drlz.com.ua) и перечень реимбурсации МОЗ «Доступні ліки». Обновляется ежедневно. Горячая линия НСЗУ: <strong>16-77</strong>.",
      dataFreshness: (nhsu, dls) => `НСЗУ: ${nhsu || "актуально"} · ДЛС: ${dls || "актуально"}`,
      footerStats: (total, retail) => `В базе: ${total} отделений (${retail} по программе психотропных/наркотических ЛС)`,
      loading: "Загрузка базы аптек...",
      loadError: "Не удалось загрузить базу аптек (data/pharmacies.json). Проверьте, запущен ли сайт через HTTP-сервер.",
      foundSummary: (count, scope) => `Найдено <strong>${count}</strong> ${pluralRu(count, "аптека", "аптеки", "аптек")}${scope ? ` — ${scope}` : ""}`,
      statusActive: (cnt) => `Активна · ${cnt} ${pluralRu(cnt, "рецепт", "рецепта", "рецептов")} / 90 дн.`,
      statusInactive: "Лицензия есть · 0 отпусков за 90 дн.",
      distanceKm: (km) => `${km < 10 ? km.toFixed(1) : Math.round(km)} км`,
      lastDispensed: (date) => `Последний отпуск: ${date}`,
      innHighlight: (inn, cnt, last) =>
        `По препарату <strong>«${escapeHtml(inn)}»</strong>: <strong>${cnt}</strong> ${pluralRu(cnt, "рецепт", "рецепта", "рецептов")} за 90 дн.${last ? ` · последний отпуск ${escapeHtml(last)}` : ""}`,
      weekendOpen: "Работает в выходные",
      hoursCheckPhone: "График работы уточняйте по телефону",
      licenseValid: (exp) => `Лицензия ДЛС до ${exp}`,
      licenseExtended: "Лицензия ДЛС (продлена на время военного положения)",
      licenseVerified: "Есть в реестре НСЗУ",
      innsLabel: "Отпускали за 90 дн.:",
      btnCall: "Позвонить",
      btnRoute: "Построить маршрут",
      btnRouteGoogle: "Построить маршрут (Google Maps)",
      btnCopyOne: "Скопировать для пациента",
      noPhone: "Телефон не указан",
      catalogTitleInn: (inn) => `Зарегистрированные препараты в Украине с активным действующим веществом «${inn}»`,
      catalogTitlePalliative: "Опиоиды по программе «Доступні ліки» (МОЗ)",
      catalogHide: "Свернуть",
      catalogShow: (n) => `Показать формы и дозировки (${n})`,
      catalogAllForms: "Все формы",
      catalogReimbOnly: "«Доступні ліки»",
      catalogSelectedHint: (label) => `Выбрано для сообщения пациенту: <strong>${escapeHtml(label)}</strong>`,
      catalogClearSel: "Сбросить",
      catalogClickHint: "Нажмите на нужную форму/дозировку, чтобы добавить её в сообщение для пациента.",
      catalogNote:
        "Справочник ДРЛЗ показывает официально зарегистрированные в Украине торговые названия, формы и дозировки. База НСЗУ фиксирует отпуск по действующему веществу (МНН) без разбивки на формы — наличие конкретной дозировки уточняйте по телефону.",
      reimbFree: "Безоплатно («Доступні ліки»)",
      reimbCopay: (copay) => `Доплата ${copay} грн («Доступні ліки»)`,
      reimbRetail: (retail) => `розн. ${retail} грн`,
      formGroups: {
        tablets: "Таблетки",
        injections: "Ампулы / инъекции",
        patches: "Пластыри",
        capsules: "Капсулы",
        oral_solution: "Раствор оральный",
        spray: "Спрей",
        other: "Другие формы",
      },
      emptyTitle: "По вашему запросу аптек не найдено",
      emptyDesc:
        "Попробуйте указать областной центр, убрать фильтр по конкретному препарату или позвонить на бесплатную горячую линию НСЗУ 16-77.",
      fallbackNearest: (city, count) =>
        `В н.п. <strong>${escapeHtml(city)}</strong> аптек с выбранной программой в реестре НСЗУ не найдено. Ниже показаны <strong>${count} ближайших лицензированных аптек</strong> (отсортированы по расстоянию):`,
      fallbackOblast: (city, oblast) =>
        `В н.п. <strong>${escapeHtml(city)}</strong> аптек с выбранной программой не найдено. Показаны действующие лицензированные аптеки по области (<strong>${escapeHtml(oblast)}</strong>):`,
      fallbackDrugInCity: (city, drug) =>
        `В н.п. <strong>${escapeHtml(city)}</strong> есть лицензированные аптеки, но в базе НСЗУ нет отметок об отпуске <strong>«${escapeHtml(drug)}»</strong> за последние 90 дней. Сначала показаны местные аптеки (уточните наличие или заказ со склада по телефону), а ниже — ближайшие аптеки, где <strong>«${escapeHtml(drug)}»</strong> реально отпускался:`,
      geoBanner: "Показаны ближайшие лицензированные аптеки от вашего текущего местоположения.",
      geoDenied: "Не удалось получить геолокацию. Введите название города или области вручную.",
      geoSearching: "Определяем местоположение...",
      toastCopiedCard: "Контакты аптеки и памятка скопированы для пациента",
      toastCopiedList: "Список аптек и памятка скопированы для пациента",
      toastCopiedLink: "Ссылка на результаты поиска скопирована",
      toastNothingToCopy: "Нет аптек для копирования",
      copyHeaderSingle: "Аптека с лицензией на психотропные/наркотические препараты (е-рецепт):",
      copyHeaderList: (city, drug) =>
        `Аптеки с лицензией на психотропные/наркотические препараты (е-рецепт)${city ? ` — ${city}` : ""}${drug ? ` (${drug})` : ""}:`,
      copyFooter: [
        "Памятка перед визитом в аптеку:",
        "• Обязательно позвоните в аптеку заранее и уточните наличие конкретной формы выпуска (таблетки, ампулы, пластырь и т. п.) и нужной дозировки. Если сейчас нет в наличии — уточните возможность заказать со склада за 1–2 дня.",
        "• Срок действия е-рецепта на психотропные/наркотические препараты — 10 календарных дней с даты выписки (после окончания срока нужен новый рецепт врача).",
        "• Возьмите с собой номер е-рецепта и 4-значный код погашения из SMS (или распечатанную памятку). Выкупить лекарство может как сам пациент, так и родственник; допускается частичный отпуск.",
        "• Бесплатная горячая линия НСЗУ (если возникнут вопросы в аптеке): 16-77.",
      ].join("\n"),
      suggestionOblast: "Область",
      suggestionCity: "Населённый пункт",
      suggestionNearbyCity: "Ближайшие аптеки рядом",
      suggestionDrug: "Действующее вещество (МНН)",
    },
    uk: {
      pageTitle: "Швидкий та зручний пошук в аптеках рецептурних психотропних і наркотичних препаратів (за електронними рецептами)",
      brandTitle: "Аптеки з е-рецептом",
      brandSub: "Психотропні та наркотичні препарати · Україна",
      heroTitle: "Швидкий та зручний пошук в аптеках рецептурних психотропних і наркотичних препаратів (за електронними рецептами)",
      heroLead:
        "Введіть місто або область — покажемо аптеки з офіційною ліцензією, реальною історією відпуску за останні 90 днів, прямим телефоном і готовим текстом для пацієнта.",
      cityLabel: "Місто, селище або область",
      cityPlaceholder: "Малин, Житомир, Київ, Львів...",
      drugLabel: "Препарат або діюча речовина (необов'язково)",
      drugPlaceholder: "Сибазон, діазепам, Ксанакс...",
      nearMeBtn: "Поруч зі мною",
      quickDrugsLabel: "Часті запити:",
      progRetail: "Наркотичні та психотропні (е-рецепт)",
      progPalliative: "Паліативна допомога (опіоїди, «Доступні ліки»)",
      progCannabis: "Препарати на основі медичного канабісу",
      progAll: "Усі контрольовані програми",
      activeOnlyLabel: "Лише з відпуском за останні 90 днів",
      shareLinkBtn: "Посилання для пацієнта",
      copyListBtn: "Скопіювати список",
      viewList: "Список",
      viewMap: "На мапі (Google)",
      loadMore: "Показати ще",
      guideHeading: "Пам'ятка для пацієнта перед візитом до аптеки",
      guide1Title: "Зателефонуйте перед поїздкою",
      guide1Text:
        "Ліцензія дає право продавати препарат, але наявність конкретної форми випуску (таблетки, ампули, пластир тощо) та потрібного дозування обов’язково уточнюйте за телефоном аптеки. За відсутності багато аптек замовляють ліки зі складу під ваш рецепт за 1–2 дні.",
      guide2Title: "Строк дії е-рецепта — 10 днів",
      guide2Text:
        "Електронний рецепт на наркотичні та психотропні препарати діє 10 календарних днів з дати виписки. Після завершення строку потрібен новий рецепт лікаря.",
      guide3Title: "Що взяти із собою",
      guide3Text:
        "Номер е-рецепта і 4-значний код погашення з SMS (або роздруковану пам'ятку). Забрати ліки може як сам пацієнт, так і родич. Дозволено частковий відпуск.",
      footerSources:
        "Джерела даних: відкриті реєстри НСЗУ, Держлікслужби, ДРЛЗ (drlz.com.ua) та перелік реімбурсації МОЗ «Доступні ліки». Оновлюється щодня. Гаряча лінія НСЗУ: <strong>16-77</strong>.",
      dataFreshness: (nhsu, dls) => `НСЗУ: ${nhsu || "актуально"} · ДЛС: ${dls || "актуально"}`,
      footerStats: (total, retail) => `У базі: ${total} відділень (${retail} за програмою психотропних/наркотичних ЛЗ)`,
      loading: "Завантаження бази аптек...",
      loadError: "Не вдалося завантажити базу аптек (data/pharmacies.json). Перевірте, чи відкрито сайт через HTTP-сервер.",
      foundSummary: (count, scope) => `Знайдено <strong>${count}</strong> ${pluralUk(count, "аптеку", "аптеки", "аптек")}${scope ? ` — ${scope}` : ""}`,
      statusActive: (cnt) => `Активна · ${cnt} ${pluralUk(cnt, "рецепт", "рецепти", "рецептів")} / 90 дн.`,
      statusInactive: "Ліцензія є · 0 відпусків за 90 дн.",
      distanceKm: (km) => `${km < 10 ? km.toFixed(1) : Math.round(km)} км`,
      lastDispensed: (date) => `Останній відпуск: ${date}`,
      innHighlight: (inn, cnt, last) =>
        `За речовиною <strong>«${escapeHtml(inn)}»</strong>: <strong>${cnt}</strong> ${pluralUk(cnt, "рецепт", "рецепти", "рецептів")} за 90 дн.${last ? ` · останній відпуск ${escapeHtml(last)}` : ""}`,
      weekendOpen: "Працює у вихідні",
      hoursCheckPhone: "Графік роботи уточнюйте за телефоном",
      licenseValid: (exp) => `Ліцензія ДЛС до ${exp}`,
      licenseExtended: "Ліцензія ДЛС (продовжена на час воєнного стану)",
      licenseVerified: "Є в реєстрі НСЗУ",
      innsLabel: "Відпускали за 90 дн.:",
      btnCall: "Зателефонувати",
      btnRoute: "Прокласти маршрут",
      btnRouteGoogle: "Прокласти маршрут (Google Maps)",
      btnCopyOne: "Скопіювати для пацієнта",
      noPhone: "Телефон не вказано",
      catalogTitleInn: (inn) => `Зареєстровані препарати в Україні з активною діючою речовиною «${inn}»`,
      catalogTitlePalliative: "Опіоїди за програмою «Доступні ліки» (МОЗ)",
      catalogHide: "Згорнути",
      catalogShow: (n) => `Показати форми та дозування (${n})`,
      catalogAllForms: "Усі форми",
      catalogReimbOnly: "«Доступні ліки»",
      catalogSelectedHint: (label) => `Обрано для повідомлення пацієнту: <strong>${escapeHtml(label)}</strong>`,
      catalogClearSel: "Скинути",
      catalogClickHint: "Натисніть на потрібну форму/дозування, щоб додати її в повідомлення для пацієнта.",
      catalogNote:
        "Довідник ДРЛЗ показує офіційно зареєстровані в Україні торговельні назви, форми та дозування. База НСЗУ фіксує відпуск за діючою речовиною (МНН) без поділу на форми — наявність конкретного дозування уточнюйте телефоном.",
      reimbFree: "Безоплатно («Доступні ліки»)",
      reimbCopay: (copay) => `Доплата ${copay} грн («Доступні ліки»)`,
      reimbRetail: (retail) => `роздр. ${retail} грн`,
      formGroups: {
        tablets: "Таблетки",
        injections: "Ампули / ін'єкції",
        patches: "Пластирі",
        capsules: "Капсули",
        oral_solution: "Розчин оральний",
        spray: "Спрей",
        other: "Інші форми",
      },
      emptyTitle: "За вашим запитом аптек не знайдено",
      emptyDesc:
        "Спробуйте вказати обласний центр, зняти фільтр за конкретним препаратом або зателефонувати на безкоштовну гарячу лінію НСЗУ 16-77.",
      fallbackNearest: (city, count) =>
        `У н.п. <strong>${escapeHtml(city)}</strong> аптек із обраною програмою в реєстрі НСЗУ не знайдено. Нижче показані <strong>${count} найближчих ліцензованих аптек</strong> (відсортовано за відстанню):`,
      fallbackOblast: (city, oblast) =>
        `У н.п. <strong>${escapeHtml(city)}</strong> аптек із обраною програмою не знайдено. Показано діючі ліцензовані аптеки в області (<strong>${escapeHtml(oblast)}</strong>):`,
      fallbackDrugInCity: (city, drug) =>
        `У н.п. <strong>${escapeHtml(city)}</strong> є ліцензовані аптеки, але в базі НСЗУ немає позначок про відпуск <strong>«${escapeHtml(drug)}»</strong> за останні 90 днів. Спочатку показані місцеві аптеки (уточніть наявність або замовлення зі складу телефоном), а нижче — найближчі аптеки, де <strong>«${escapeHtml(drug)}»</strong> реально відпускався:`,
      geoBanner: "Показано найближчі ліцензовані аптеки від вашого поточного місцезнаходження.",
      geoDenied: "Не вдалося отримати геолокацію. Введіть назву міста або області вручну.",
      geoSearching: "Визначаємо місцезнаходження...",
      toastCopiedCard: "Контакти аптеки та пам’ятку скопійовано для пацієнта",
      toastCopiedList: "Список аптек і пам’ятку скопійовано для пацієнта",
      toastCopiedLink: "Посилання на результати пошуку скопійовано",
      toastNothingToCopy: "Немає аптек для копіювання",
      copyHeaderSingle: "Аптека з ліцензією на психотропні/наркотичні препарати (е-рецепт):",
      copyHeaderList: (city, drug) =>
        `Аптеки з ліцензією на психотропні/наркотичні препарати (е-рецепт)${city ? ` — ${city}` : ""}${drug ? ` (${drug})` : ""}:`,
      copyFooter: [
        "Пам’ятка перед візитом до аптеки:",
        "• Обов’язково зателефонуйте в аптеку заздалегідь та уточніть наявність конкретної форми випуску (таблетки, ампули, пластир тощо) і потрібного дозування. Якщо зараз немає — уточніть можливість замовити зі складу за 1–2 дні.",
        "• Строк дії е-рецепта на психотропні/наркотичні препарати — 10 календарних днів з дати виписки (після завершення строку потрібен новий рецепт лікаря).",
        "• Візьміть із собою номер е-рецепта та 4-значний код погашення з SMS (або роздруковану пам’ятку). Викупити ліки може як сам пацієнт, так і родич; дозволено частковий відпуск.",
        "• Безкоштовна гаряча лінія НСЗУ (якщо виникнуть запитання в аптеці): 16-77.",
      ].join("\n"),
      suggestionOblast: "Область",
      suggestionCity: "Населений пункт",
      suggestionNearbyCity: "Найближчі аптеки поруч",
      suggestionDrug: "Діюча речовина (МНН)",
    },
  };

  // Русскоязычные и устаревшие названия городов и областей -> официальные украинские названия в реестре НСЗУ
  const LOCATION_ALIASES = {
    киев: "київ",
    киеве: "київ",
    киевская: "київська",
    харьков: "харків",
    харьковская: "харківська",
    одесса: "одеса",
    одесская: "одеська",
    днепр: "дніпро",
    днепропетровск: "дніпро",
    днепропетровская: "дніпропетровська",
    львов: "львів",
    львовская: "львівська",
    запорожье: "запоріжжя",
    запорожская: "запорізька",
    николаев: "миколаїв",
    николаевская: "миколаївська",
    винница: "вінниця",
    винницкая: "вінницька",
    ровно: "рівне",
    ровненская: "рівненська",
    чернигов: "чернігів",
    черниговская: "чернігівська",
    черновцы: "чернівці",
    черновицкая: "чернівецька",
    черкассы: "черкаси",
    черкасская: "черкаська",
    кропивницкий: "кропивницький",
    кировоград: "кропивницький",
    кировоградская: "кіровоградська",
    тернополь: "тернопіль",
    тернопольская: "тернопільська",
    "ивано-франковск": "івано-франківськ",
    "ивано франковск": "івано-франківськ",
    "ивано-франковская": "івано-франківська",
    хмельницкий: "хмельницький",
    хмельницкая: "хмельницька",
    луцк: "луцьк",
    волынская: "волинська",
    закарпатская: "закарпатська",
    житомирская: "житомирська",
    сумская: "сумська",
    сумы: "суми",
    полтавская: "полтавська",
    херсонская: "херсонська",
    донецкая: "донецька",
    "кривой рог": "кривий ріг",
    "белая церковь": "біла церква",
    кременчуг: "кременчук",
    каменское: "кам'янське",
    днепродзержинск: "кам'янське",
    "новоград-волынский": "звягель",
    "новоград волынский": "звягель",
    краматорск: "краматорськ",
    славянск: "слов'янськ",
    бровары: "бровари",
    борисполь: "бориспіль",
    ирпень: "ірпінь",
    вышгород: "вишгород",
    фастов: "фастів",
    бердичев: "бердичів",
    коростышев: "коростишів",
    радомышль: "радомишль",
    олевск: "олевськ",
    дрогобыч: "дрогобич",
    коломыя: "коломия",
    смела: "сміла",
    нежин: "ніжин",
    ахтырка: "охтирка",
    измаил: "ізмаїл",
    черноморск: "чорноморськ",
    никополь: "нікополь",
    новомосковск: "самар",
    "каменец-подольский": "кам'янець-подільський",
    "каменец подольский": "кам'янець-подільський",
    миргород: "миргород",
    лубны: "лубни",
    прилуки: "прилуки",
    конотоп: "конотоп",
    шостка: "шостка",
    вознесенск: "вознесенськ",
    первомайск: "первомайськ",
    южноукраинск: "південноукраїнськ",
    умань: "умань",
    обухов: "обухів",
    васильков: "васильків",
    бородянка: "бородянка",
    иванков: "іванків",
  };

  // Справочник координат популярных городов/городков, где может не быть своей лицензированной аптеки,
  // чтобы мгновенно показать ближайшие аптеки с точным расстоянием в км.
  const EXTRA_SETTLEMENTS = [
    { city: "Ірпінь", oblast: "КИЇВСЬКА", lat: 50.5218, lng: 30.2506 },
    { city: "Буча", oblast: "КИЇВСЬКА", lat: 50.5434, lng: 30.212 },
    { city: "Бровари", oblast: "КИЇВСЬКА", lat: 50.5111, lng: 30.7903 },
    { city: "Вишгород", oblast: "КИЇВСЬКА", lat: 50.5836, lng: 30.4864 },
    { city: "Вишневе", oblast: "КИЇВСЬКА", lat: 50.3869, lng: 30.3692 },
    { city: "Боярка", oblast: "КИЇВСЬКА", lat: 50.3193, lng: 30.2966 },
    { city: "Васильків", oblast: "КИЇВСЬКА", lat: 50.1783, lng: 30.3204 },
    { city: "Обухів", oblast: "КИЇВСЬКА", lat: 50.11, lng: 30.6225 },
    { city: "Фастів", oblast: "КИЇВСЬКА", lat: 50.0793, lng: 29.9182 },
    { city: "Макарів", oblast: "КИЇВСЬКА", lat: 50.4642, lng: 29.8117 },
    { city: "Бородянка", oblast: "КИЇВСЬКА", lat: 50.6442, lng: 29.9324 },
    { city: "Іванків", oblast: "КИЇВСЬКА", lat: 50.9333, lng: 29.9 },
    { city: "Переяслав", oblast: "КИЇВСЬКА", lat: 50.065, lng: 31.4422 },
    { city: "Славутич", oblast: "КИЇВСЬКА", lat: 51.522, lng: 30.751 },
    { city: "Яготин", oblast: "КИЇВСЬКА", lat: 50.2564, lng: 31.7817 },
    { city: "Чорноморськ", oblast: "ОДЕСЬКА", lat: 46.3017, lng: 30.6569 },
    { city: "Південне", oblast: "ОДЕСЬКА", lat: 46.6238, lng: 31.1011 },
    { city: "Трускавець", oblast: "ЛЬВІВСЬКА", lat: 49.2775, lng: 23.5061 },
    { city: "Стрий", oblast: "ЛЬВІВСЬКА", lat: 49.2623, lng: 23.8502 },
    { city: "Дрогобич", oblast: "ЛЬВІВСЬКА", lat: 49.3504, lng: 23.5055 },
    { city: "Шептицький", oblast: "ЛЬВІВСЬКА", lat: 50.3867, lng: 24.2289 },
    { city: "Яремче", oblast: "ІВАНО-ФРАНКІВСЬКА", lat: 48.45, lng: 24.5522 },
    { city: "Калуш", oblast: "ІВАНО-ФРАНКІВСЬКА", lat: 49.0269, lng: 24.3656 },
    { city: "Коломия", oblast: "ІВАНО-ФРАНКІВСЬКА", lat: 48.5306, lng: 25.0403 },
    { city: "Мукачево", oblast: "ЗАКАРПАТСЬКА", lat: 48.4414, lng: 22.7178 },
    { city: "Хуст", oblast: "ЗАКАРПАТСЬКА", lat: 48.1814, lng: 23.2978 },
    { city: "Кам'янець-Подільський", oblast: "ХМЕЛЬНИЦЬКА", lat: 48.6833, lng: 26.5833 },
    { city: "Шепетівка", oblast: "ХМЕЛЬНИЦЬКА", lat: 50.1833, lng: 27.0667 },
    { city: "Нетішин", oblast: "ХМЕЛЬНИЦЬКА", lat: 50.33, lng: 26.64 },
    { city: "Ковель", oblast: "ВОЛИНСЬКА", lat: 51.212, lng: 24.7097 },
    { city: "Володимир", oblast: "ВОЛИНСЬКА", lat: 50.8481, lng: 24.3222 },
    { city: "Нововолинськ", oblast: "ВОЛИНСЬКА", lat: 50.7272, lng: 24.1653 },
    { city: "Дубно", oblast: "РІВНЕНСЬКА", lat: 50.4169, lng: 25.7344 },
    { city: "Сарни", oblast: "РІВНЕНСЬКА", lat: 51.3375, lng: 26.6019 },
    { city: "Вараш", oblast: "РІВНЕНСЬКА", lat: 51.3444, lng: 25.8508 },
    { city: "Умань", oblast: "ЧЕРКАСЬКА", lat: 48.7487, lng: 30.2215 },
    { city: "Сміла", oblast: "ЧЕРКАСЬКА", lat: 49.2228, lng: 31.8731 },
    { city: "Канів", oblast: "ЧЕРКАСЬКА", lat: 49.7547, lng: 31.4556 },
    { city: "Кременчук", oblast: "ПОЛТАВСЬКА", lat: 49.0658, lng: 33.41 },
    { city: "Миргород", oblast: "ПОЛТАВСЬКА", lat: 49.9658, lng: 33.6114 },
    { city: "Лубни", oblast: "ПОЛТАВСЬКА", lat: 50.0161, lng: 32.9994 },
    { city: "Ніжин", oblast: "ЧЕРНІГІВСЬКА", lat: 51.0481, lng: 31.8869 },
    { city: "Прилуки", oblast: "ЧЕРНІГІВСЬКА", lat: 50.5886, lng: 32.3878 },
    { city: "Конотоп", oblast: "СУМСЬКА", lat: 51.2403, lng: 33.2026 },
    { city: "Шостка", oblast: "СУМСЬКА", lat: 51.8631, lng: 33.4697 },
    { city: "Охтирка", oblast: "СУМСЬКА", lat: 50.3106, lng: 34.8989 },
    { city: "Павлоград", oblast: "ДНІПРОПЕТРОВСЬКА", lat: 48.5343, lng: 35.871 },
    { city: "Нікополь", oblast: "ДНІПРОПЕТРОВСЬКА", lat: 47.5712, lng: 34.3964 },
    { city: "Самар", oblast: "ДНІПРОПЕТРОВСЬКА", lat: 48.6378, lng: 35.2286 },
    { city: "Жовті Води", oblast: "ДНІПРОПЕТРОВСЬКА", lat: 48.3489, lng: 33.5025 },
    { city: "Лозова", oblast: "ХАРКІВСЬКА", lat: 48.8894, lng: 36.3175 },
    { city: "Чугуїв", oblast: "ХАРКІВСЬКА", lat: 49.8358, lng: 36.6864 },
    { city: "Олександрія", oblast: "КІРОВОГРАДСЬКА", lat: 48.6688, lng: 33.1159 },
    { city: "Світловодськ", oblast: "КІРОВОГРАДСЬКА", lat: 49.0511, lng: 33.2067 },
    { city: "Вознесенськ", oblast: "МИКОЛАЇВСЬКА", lat: 47.5647, lng: 31.3372 },
    { city: "Первомайськ", oblast: "МИКОЛАЇВСЬКА", lat: 48.0442, lng: 30.8506 },
    { city: "Південноукраїнськ", oblast: "МИКОЛАЇВСЬКА", lat: 47.8219, lng: 31.1833 },
    { city: "Жмеринка", oblast: "ВІННИЦЬКА", lat: 49.0384, lng: 28.1056 },
    { city: "Могилів-Подільський", oblast: "ВІННИЦЬКА", lat: 48.445, lng: 27.7981 },
    { city: "Хмільник", oblast: "ВІННИЦЬКА", lat: 49.5569, lng: 27.9572 },
    { city: "Козятин", oblast: "ВІННИЦЬКА", lat: 49.7167, lng: 28.8333 },
    { city: "Радомишль", oblast: "ЖИТОМИРСЬКА", lat: 50.4956, lng: 29.2336 },
    { city: "Коростишів", oblast: "ЖИТОМИРСЬКА", lat: 50.3167, lng: 29.0583 },
    { city: "Баранівка", oblast: "ЖИТОМИРСЬКА", lat: 50.2964, lng: 27.6656 },
    { city: "Чуднів", oblast: "ЖИТОМИРСЬКА", lat: 50.0528, lng: 28.0972 },
    { city: "Хорошів", oblast: "ЖИТОМИРСЬКА", lat: 50.5975, lng: 28.4414 },
  ];

  const state = {
    lang: "ru",
    data: null,
    uaSettlements: null,
    pharmacies: [],
    innsMeta: [],
    drugCatalog: {},
    cityIndex: [],
    cityQuery: "",
    selectedLocation: null,
    urlOblast: "",
    drugQuery: "",
    selectedInn: "",
    lastCatalogInn: "",
    catalogFormFilter: "all",
    catalogCollapsed: true,
    selectedPres: null,
    program: "retail",
    activeOnly: false,
    view: "list",
    userCoords: null,
    visibleCount: 30,
    lastRendered: [],
    map: null,
    tileLayer: null,
    markersLayer: null,
  };

  // DOM
  const els = {
    cityInput: document.getElementById("city-input"),
    cityClear: document.getElementById("city-clear"),
    citySuggestions: document.getElementById("city-suggestions"),
    drugInput: document.getElementById("drug-input"),
    drugClear: document.getElementById("drug-clear"),
    drugSuggestions: document.getElementById("drug-suggestions"),
    geoBtn: document.getElementById("geo-btn"),
    quickDrugs: document.getElementById("quick-drugs"),
    programSelect: document.getElementById("program-select"),
    activeOnlyCheckbox: document.getElementById("active-only-checkbox"),
    copyLinkBtn: document.getElementById("copy-link-btn"),
    copyListBtn: document.getElementById("copy-list-btn"),
    resultsSummary: document.getElementById("results-summary"),
    catalogPanel: document.getElementById("drug-catalog-panel"),
    noticeBanner: document.getElementById("notice-banner"),
    mapWrapper: document.getElementById("map-wrapper"),
    cardsList: document.getElementById("cards-list"),
    loadMoreWrap: document.getElementById("load-more-wrap"),
    loadMoreBtn: document.getElementById("load-more-btn"),
    viewListBtn: document.getElementById("view-list-btn"),
    viewMapBtn: document.getElementById("view-map-btn"),
    dataFreshness: document.getElementById("data-freshness"),
    footerStats: document.getElementById("footer-stats"),
    langUk: document.getElementById("lang-uk"),
    langRu: document.getElementById("lang-ru"),
    toast: document.getElementById("toast"),
  };

  // Utilities
  function t(key, ...args) {
    const val = I18N[state.lang][key];
    return typeof val === "function" ? val(...args) : val;
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function pluralRu(n, one, few, many) {
    const mod10 = n % 10;
    const mod100 = n % 100;
    if (mod10 === 1 && mod100 !== 11) return one;
    if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return few;
    return many;
  }

  function pluralUk(n, one, few, many) {
    return pluralRu(n, one, few, many);
  }

  // Нормализация для двуязычного поиска (УКР / РУС)
  function normalizeText(str) {
    if (!str) return "";
    let s = String(str)
      .toLowerCase()
      .replace(/[’ʼ`']/g, "'")
      .replace(/ё/g, "е")
      .replace(/ґ/g, "г")
      .replace(/\s+/g, " ")
      .trim();
    if (LOCATION_ALIASES[s]) {
      return LOCATION_ALIASES[s];
    }
    if (s.includes(" ")) {
      return s
        .split(" ")
        .map((w) => LOCATION_ALIASES[w] || w)
        .join(" ");
    }
    return s;
  }

  // Фонетический ключ (уравнивает и/ы/і/ї, е/є/э) для нечёткого RU↔UA совпадения
  function phoneticKey(str) {
    return normalizeText(str)
      .replace(/^(м\.|с\.|сел\.|смт\.?|с-ще\.?|г\.|обл\.?)\s*/i, "")
      .replace(/[ііїыи]/g, "и")
      .replace(/[єеэ]/g, "е")
      .replace(/[ьъ]/g, "")
      .replace(/['\-.,]/g, " ")
      .replace(/\s+/g, " ")
      .trim();
  }

  function formatTitleCase(str) {
    if (!str) return "";
    const keepUpper = new Set(["КП", "ПП", "ТОВ", "ФОП", "ПРАТ", "АТ", "ЖМР", "КМР", "ЦМА", "ЦРА", "АМР", "ЛЗ", "МНН", "НСЗУ", "ДЛС", "ІС", "IC", "АР"]);
    return String(str)
      .split(/(\s+|-|")/)
      .map((part) => {
        if (!part || /^[\s"-]+$/.test(part)) return part;
        const upper = part.toUpperCase();
        if (keepUpper.has(upper)) return upper;
        if (/^(м\.|с\.|сел\.|смт\.?|вул\.|пр\.|просп\.|пл\.|бул\.|пров\.|обл\.|р-н)$/i.test(part)) {
          return part.toLowerCase();
        }
        if (part === part.toUpperCase() && part.length > 1) {
          return part.charAt(0).toUpperCase() + part.slice(1).toLowerCase();
        }
        return part;
      })
      .join("");
  }

  function formatOblastName(oblast) {
    if (!oblast) return "";
    const up = oblast.toUpperCase();
    if (up === "М.КИЇВ") return "м. Київ";
    if (up === "М.СЕВАСТОПОЛЬ") return "м. Севастополь";
    if (up === "АВТОНОМНА РЕСПУБЛІКА КРИМ") return "АР Крим";
    return formatTitleCase(oblast) + " обл.";
  }

  function formatPhone(raw) {
    if (!raw) return "";
    const digits = raw.replace(/\D/g, "");
    if (digits.length === 12 && digits.startsWith("380800")) {
      return `0 800 ${digits.slice(6, 8)} ${digits.slice(8, 10)} ${digits.slice(10, 12)}`;
    }
    if (digits.length === 12 && digits.startsWith("380")) {
      return `+380 ${digits.slice(3, 5)} ${digits.slice(5, 8)} ${digits.slice(8, 10)} ${digits.slice(10, 12)}`;
    }
    return raw;
  }

  function formatDateUa(iso) {
    if (!iso || !/^\d{4}-\d{2}-\d{2}$/.test(iso)) return iso || "";
    const [y, m, d] = iso.split("-");
    return `${d}.${m}.${y}`;
  }

  function haversineKm(lat1, lng1, lat2, lng2) {
    const R = 6371;
    const toRad = (deg) => (deg * Math.PI) / 180;
    const dLat = toRad(lat2 - lat1);
    const dLng = toRad(lng2 - lng1);
    const a =
      Math.sin(dLat / 2) ** 2 +
      Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLng / 2) ** 2;
    return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  }

  let toastTimer = null;
  function showToast(msg) {
    els.toast.textContent = msg;
    els.toast.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => els.toast.classList.remove("show"), 2600);
  }

  async function copyToClipboard(text) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch (_) {
      // Fallback below
    }
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    const ok = document.execCommand("copy");
    document.body.removeChild(ta);
    return ok;
  }

  // Язык
  function applyLanguage() {
    document.documentElement.lang = state.lang;
    document.title = t("pageTitle");
    els.langUk.classList.toggle("active", state.lang === "uk");
    els.langRu.classList.toggle("active", state.lang === "ru");

    document.querySelectorAll("[data-i18n]").forEach((node) => {
      const key = node.getAttribute("data-i18n");
      if (!I18N[state.lang][key]) return;
      if (key === "footerSources") {
        node.innerHTML = t(key);
      } else {
        node.textContent = t(key);
      }
    });

    document.querySelectorAll("[data-i18n-placeholder]").forEach((node) => {
      const key = node.getAttribute("data-i18n-placeholder");
      if (I18N[state.lang][key]) {
        node.setAttribute("placeholder", t(key));
      }
    });

    if (state.map) {
      applyGoogleTileLayer();
    }

    if (state.data) {
      const m = state.data.meta;
      els.dataFreshness.textContent = t("dataFreshness", m.nhsu_updated_at, formatDateUa(m.dls_updated_at));
      els.footerStats.textContent = t("footerStats", m.total_pharmacies, m.retail_controlled_count);
      render();
    }
  }

  // Построение индекса городов и областей для мгновенного автодополнения
  function buildIndexes() {
    const cityMap = new Map();
    const oblastMap = new Map();

    for (const p of state.pharmacies) {
      if (p.oblast) {
        const oKey = p.oblast.toUpperCase();
        if (!oblastMap.has(oKey)) {
          const oLabel = formatOblastName(p.oblast);
          oblastMap.set(oKey, {
            type: "oblast",
            label: oLabel,
            sub: "",
            raion: "",
            raw: p.oblast,
            oblast: p.oblast,
            key: phoneticKey(p.oblast),
            altKeys: [],
            subKey: phoneticKey(oLabel),
            count: 0,
            retailCount: 0,
            pop: 0,
          });
        }
        const oObj = oblastMap.get(oKey);
        oObj.count += 1;
        if (p.flags && p.flags.retail) oObj.retailCount += 1;
      }

      if (p.city) {
        const cKey = `${p.oblast}|${p.city}`.toUpperCase();
        if (!cityMap.has(cKey)) {
          const oLabel = formatOblastName(p.oblast);
          cityMap.set(cKey, {
            type: "city",
            label: formatTitleCase(p.city),
            sub: oLabel,
            raion: "",
            raw: p.city,
            oblast: p.oblast,
            key: phoneticKey(p.city),
            altKeys: [],
            subKey: phoneticKey(oLabel),
            latSum: 0,
            lngSum: 0,
            coordCnt: 0,
            count: 0,
            retailCount: 0,
            pop: 0,
          });
        }
        const cObj = cityMap.get(cKey);
        cObj.count += 1;
        if (p.flags && p.flags.retail) cObj.retailCount += 1;
        if (p.lat && p.lng) {
          cObj.latSum += p.lat;
          cObj.lngSum += p.lng;
          cObj.coordCnt += 1;
        }
      }
    }

    const index = [];
    const existingByOblastKey = new Map();
    for (const c of cityMap.values()) {
      c.lat = c.coordCnt ? c.latSum / c.coordCnt : null;
      c.lng = c.coordCnt ? c.lngSum / c.coordCnt : null;
      index.push(c);
      existingByOblastKey.set(`${(c.oblast || "").toUpperCase()}|${c.key}`, c);
    }
    for (const o of oblastMap.values()) {
      if (o.raw !== "М.КИЇВ") index.push(o);
    }

    // Добавляем все населённые пункты Украины, чтобы для любого города/села работал поиск ближайших аптек
    if (state.uaSettlements && Array.isArray(state.uaSettlements.items)) {
      const { oblasts = [], raions = [], items = [] } = state.uaSettlements;
      for (let i = 0; i < items.length; i += 1) {
        const row = items[i];
        const name = row[0];
        const oblast = oblasts[row[1]] || "";
        const raion = raions[row[2]] || "";
        const lat = row[3];
        const lng = row[4];
        const pop = row[5] || 0;
        const altStr = row[6] || "";
        const k = phoneticKey(name);
        if (!k) continue;
        const altKeys = altStr ? altStr.split("|").map(phoneticKey).filter((ak) => ak && ak !== k) : [];
        const oLabel = formatOblastName(oblast);
        const subText = raion ? `${oLabel}, ${raion}` : oLabel;

        const existing = existingByOblastKey.get(`${oblast.toUpperCase()}|${k}`);
        if (existing) {
          if (pop > existing.pop) existing.pop = pop;
          if (raion && !existing.raion) {
            existing.raion = raion;
            existing.sub = subText;
            existing.subKey = phoneticKey(subText);
          }
          for (const ak of altKeys) {
            if (!existing.altKeys.includes(ak)) existing.altKeys.push(ak);
          }
        } else {
          index.push({
            type: "extra_city",
            label: name,
            sub: subText,
            raion,
            raw: name,
            oblast,
            key: k,
            altKeys,
            subKey: phoneticKey(subText),
            lat,
            lng,
            count: 0,
            retailCount: 0,
            pop,
          });
        }
      }
    } else {
      for (const ex of EXTRA_SETTLEMENTS) {
        const k = phoneticKey(ex.city);
        if (!existingByOblastKey.has(`${ex.oblast.toUpperCase()}|${k}`)) {
          const oLabel = formatOblastName(ex.oblast);
          index.push({
            type: "extra_city",
            label: ex.city,
            sub: oLabel,
            raion: "",
            raw: ex.city,
            oblast: ex.oblast,
            key: k,
            altKeys: [],
            subKey: phoneticKey(oLabel),
            lat: ex.lat,
            lng: ex.lng,
            count: 0,
            retailCount: 0,
            pop: 0,
          });
        }
      }
    }

    index.sort((a, b) => b.retailCount - a.retailCount || b.count - a.count || (b.pop || 0) - (a.pop || 0));
    for (let i = 0; i < index.length; i += 1) {
      index[i]._idx = i;
    }
    state.cityIndex = index;
  }

  // Сопоставление введённого препарата (торговое название / МНН / с дозировкой) с МНН из базы НСЗУ
  function resolveDrugInn(rawQuery) {
    const q = normalizeText(rawQuery);
    if (!q) return "";
    const qPhon = phoneticKey(q);
    // Также пробуем первое слово, если ввели например «сибазон 5 мг» или «сибазон ампули»
    const firstWord = qPhon.split(" ")[0] || "";

    const matchCandidate = (cand) => {
      if (!cand) return "";
      for (const item of state.innsMeta) {
        if (item.inn === cand || phoneticKey(item.inn) === cand) return item.inn;
        for (const syn of item.synonyms || []) {
          if (syn === cand || phoneticKey(syn) === cand) return item.inn;
        }
      }
      if (cand.length >= 3) {
        for (const item of state.innsMeta) {
          if (phoneticKey(item.inn).includes(cand)) return item.inn;
          for (const syn of item.synonyms || []) {
            if (phoneticKey(syn).includes(cand)) return item.inn;
          }
        }
      }
      return "";
    };

    return matchCandidate(qPhon) || (firstWord !== qPhon ? matchCandidate(firstWord) : "");
  }

  function getInnStat(p, inn) {
    if (!inn || !p) return null;
    if (p.inn_stats && p.inn_stats[inn]) return p.inn_stats[inn];
    if (Array.isArray(p.inns) && p.inns.includes(inn)) return { cnt: 0, last: p.last_date || null };
    return null;
  }

  function formatUah(num) {
    if (typeof num !== "number" || Number.isNaN(num)) return "";
    return num.toFixed(2).replace(".", ",");
  }

  function formatWebsiteDomain(url) {
    if (!url) return "";
    return url.replace(/^https?:\/\/(www\.)?/i, "").replace(/\/.*$/, "");
  }

  function formatReimbShort(reimbArr) {
    if (!Array.isArray(reimbArr) || !reimbArr.length) return "";
    const freePacks = reimbArr.filter((r) => r.free);
    if (freePacks.length) {
      const qtys = freePacks.map((r) => `№${r.qty}`).filter((v, i, a) => a.indexOf(v) === i).join(", ");
      return `${t("reimbFree")}${qtys ? ` (${qtys})` : ""}`;
    }
    const best = reimbArr[0];
    return `${t("reimbCopay", formatUah(best.copay))} (№${best.qty}, ${t("reimbRetail", formatUah(best.retail))})`;
  }

  function formatPresentationLabel(pres) {
    if (!pres) return "";
    return [pres.brand, pres.form, pres.dosage].filter(Boolean).join(" · ");
  }

  function matchesProgram(p) {
    if (state.program === "all") return true;
    if (state.program === "retail") return Boolean(p.flags && (p.flags.retail || p.flags.privileged));
    if (state.program === "palliative") return Boolean(p.flags && p.flags.palliative);
    if (state.program === "cannabis") return Boolean(p.flags && p.flags.cannabis);
    return true;
  }

  function programCount(p) {
    if (state.program === "retail" && typeof p.cnt90_retail === "number" && p.cnt90_retail > 0) {
      return p.cnt90_retail;
    }
    return p.cnt90 || 0;
  }

  // Основная фильтрация с умным фолбэком по расстоянию / области и сортировкой по выбранному МНН
  function computeResults() {
    const basePool = state.pharmacies.filter((p) => {
      if (!matchesProgram(p)) return false;
      if (state.activeOnly && !p.active) return false;
      return true;
    });

    const resolvedInn = state.selectedInn || resolveDrugInn(state.drugQuery);
    const rawCity = state.cityQuery.trim();
    const normCity = normalizeText(rawCity);
    const phonCity = phoneticKey(rawCity);

    let noticeHtml = "";
    let scopeLabel = "";
    let results = [];
    let preserveOrder = false;

    // 1. Геолокация (если активна и город не задан)
    if (state.userCoords && !rawCity) {
      const pool = resolvedInn ? basePool.filter((p) => p.inns.includes(resolvedInn)) : basePool;
      results = pool
        .filter((p) => p.lat && p.lng)
        .map((p) => ({
          ...p,
          distanceKm: haversineKm(state.userCoords.lat, state.userCoords.lng, p.lat, p.lng),
        }))
        .sort((a, b) => a.distanceKm - b.distanceKm)
        .slice(0, 60);
      noticeHtml = t("geoBanner");
      return { results, noticeHtml, scopeLabel, resolvedInn };
    }

    // 2. Поиск по городу / области / улице
    if (rawCity) {
      let exactCityObj = null;
      if (state.selectedLocation && (state.selectedLocation.key === phonCity || phoneticKey(state.selectedLocation.label) === phonCity)) {
        exactCityObj = state.selectedLocation;
      }
      if (!exactCityObj) {
        const matchesKey = (x) => x.key === phonCity || (x.altKeys && x.altKeys.includes(phonCity));
        if (state.urlOblast) {
          const oblUp = state.urlOblast.toUpperCase();
          exactCityObj = state.cityIndex.find((x) => x.type !== "oblast" && (x.oblast || "").toUpperCase() === oblUp && matchesKey(x)) || null;
        }
        if (!exactCityObj) {
          exactCityObj =
            state.cityIndex.find((x) => x.type === "city" && matchesKey(x)) ||
            state.cityIndex.find((x) => x.type === "oblast" && (x.key === phonCity || phoneticKey(x.label) === phonCity)) ||
            state.cityIndex.find((x) => x.type === "extra_city" && matchesKey(x)) ||
            null;
        }
      }

      let locationMatches = [];
      let matchedCityCoords = null;
      let matchedOblast = null;
      let noticeLocationLabel = "";

      if (exactCityObj && exactCityObj.type === "oblast") {
        locationMatches = basePool.filter((p) => p.oblast === exactCityObj.raw);
        scopeLabel = exactCityObj.label;
        noticeLocationLabel = exactCityObj.label;
        matchedOblast = exactCityObj.raw;
      } else if (exactCityObj && exactCityObj.type === "city") {
        locationMatches = basePool.filter(
          (p) => phoneticKey(p.city) === exactCityObj.key && (!exactCityObj.oblast || p.oblast === exactCityObj.oblast)
        );
        scopeLabel = exactCityObj.label;
        noticeLocationLabel = exactCityObj.sub ? `${exactCityObj.label} (${exactCityObj.sub})` : exactCityObj.label;
        matchedOblast = exactCityObj.oblast;
        if (exactCityObj.lat && exactCityObj.lng) {
          matchedCityCoords = { lat: exactCityObj.lat, lng: exactCityObj.lng };
        }
      } else if (exactCityObj && exactCityObj.type === "extra_city") {
        locationMatches = [];
        scopeLabel = exactCityObj.label;
        noticeLocationLabel = exactCityObj.sub ? `${exactCityObj.label} (${exactCityObj.sub})` : exactCityObj.label;
        matchedOblast = exactCityObj.oblast;
        matchedCityCoords = { lat: exactCityObj.lat, lng: exactCityObj.lng };
      } else {
        const cityPrefMatches = basePool.filter(
          (p) =>
            phoneticKey(p.city).startsWith(phonCity) ||
            phoneticKey(p.oblast).startsWith(phonCity) ||
            phoneticKey(p.hromada).startsWith(phonCity)
        );
        if (cityPrefMatches.length > 0) {
          locationMatches = cityPrefMatches;
          scopeLabel = rawCity;
        } else {
          locationMatches = basePool.filter(
            (p) =>
              phoneticKey(p.city).includes(phonCity) ||
              phoneticKey(p.address).includes(phonCity) ||
              phoneticKey(p.name).includes(phonCity) ||
              phoneticKey(p.entity).includes(phonCity) ||
              normalizeText(p.address).includes(normCity)
          );
          scopeLabel = rawCity;
        }
        noticeLocationLabel = rawCity;
      }

      if (resolvedInn) {
        const drugMatches = locationMatches.filter((p) => p.inns.includes(resolvedInn));

        if (drugMatches.length > 0) {
          results = drugMatches;
        } else if (locationMatches.length > 0) {
          noticeHtml = t("fallbackDrugInCity", noticeLocationLabel || scopeLabel || rawCity, resolvedInn);
          preserveOrder = true;
          const refLat = matchedCityCoords ? matchedCityCoords.lat : locationMatches[0].lat;
          const refLng = matchedCityCoords ? matchedCityCoords.lng : locationMatches[0].lng;

          const localIds = new Set(locationMatches.map((p) => p.id));
          let nearbyWithDrug = basePool
            .filter((p) => !localIds.has(p.id) && p.inns.includes(resolvedInn) && p.lat && p.lng);

          if (refLat && refLng) {
            nearbyWithDrug = nearbyWithDrug
              .map((p) => ({ ...p, distanceKm: haversineKm(refLat, refLng, p.lat, p.lng) }))
              .sort((a, b) => a.distanceKm - b.distanceKm)
              .slice(0, 10);
          } else {
            nearbyWithDrug = nearbyWithDrug.slice(0, 10);
          }
          if (nearbyWithDrug.length > 0) {
            scopeLabel = `${scopeLabel || rawCity}${state.lang === "uk" ? " та найближчі" : " и ближайшие"}`;
          }
          results = [...locationMatches, ...nearbyWithDrug];
        } else if (matchedCityCoords) {
          const poolWithDrug = basePool.filter((p) => p.inns.includes(resolvedInn) && p.lat && p.lng);
          const nearest = poolWithDrug
            .map((p) => ({
              ...p,
              distanceKm: haversineKm(matchedCityCoords.lat, matchedCityCoords.lng, p.lat, p.lng),
            }))
            .sort((a, b) => a.distanceKm - b.distanceKm)
            .slice(0, 15);
          results = nearest;
          preserveOrder = true;
          if (nearest.length > 0) {
            noticeHtml = t("fallbackNearest", noticeLocationLabel || scopeLabel || rawCity, nearest.length);
            scopeLabel = `${scopeLabel || rawCity}${state.lang === "uk" ? " (найближчі)" : " (ближайшие)"}`;
          }
        }
      } else {
        if (locationMatches.length > 0) {
          results = locationMatches;
        } else if (matchedCityCoords) {
          const nearest = basePool
            .filter((p) => p.lat && p.lng)
            .map((p) => ({
              ...p,
              distanceKm: haversineKm(matchedCityCoords.lat, matchedCityCoords.lng, p.lat, p.lng),
            }))
            .sort((a, b) => a.distanceKm - b.distanceKm)
            .slice(0, 15);
          results = nearest;
          preserveOrder = true;
          if (nearest.length > 0) {
            noticeHtml = t("fallbackNearest", noticeLocationLabel || scopeLabel || rawCity, nearest.length);
            scopeLabel = `${scopeLabel || rawCity}${state.lang === "uk" ? " (найближчі)" : " (ближайшие)"}`;
          }
        } else if (matchedOblast) {
          const oblMatches = basePool.filter((p) => p.oblast === matchedOblast);
          results = oblMatches;
          if (oblMatches.length > 0) {
            noticeHtml = t("fallbackOblast", noticeLocationLabel || scopeLabel || rawCity, formatOblastName(matchedOblast));
          }
        }
      }
    } else {
      results = resolvedInn ? basePool.filter((p) => p.inns.includes(resolvedInn)) : basePool;
    }

    if (!preserveOrder) {
      results = [...results].sort((a, b) => {
        if (resolvedInn) {
          const sa = getInnStat(a, resolvedInn);
          const sb = getInnStat(b, resolvedInn);
          if (Boolean(sa) !== Boolean(sb)) return sa ? -1 : 1;
          if (sa && sb) {
            if ((sb.cnt || 0) !== (sa.cnt || 0)) return (sb.cnt || 0) - (sa.cnt || 0);
            if ((sb.last || "") !== (sa.last || "")) return (sb.last || "").localeCompare(sa.last || "");
          }
        }
        if (a.active !== b.active) return a.active ? -1 : 1;
        return programCount(b) - programCount(a);
      });
    }

    return { results, noticeHtml, scopeLabel, resolvedInn };
  }

  // Справочник ДРЛЗ и реимбурсации для выбранного МНН или программы «Паліативна допомога»
  function getCatalogContext(resolvedInn) {
    const catalog = state.drugCatalog || {};
    if (resolvedInn && Array.isArray(catalog[resolvedInn]) && catalog[resolvedInn].length) {
      return {
        mode: "inn",
        key: resolvedInn,
        title: t("catalogTitleInn", resolvedInn),
        items: catalog[resolvedInn].map((item, idx) => ({ ...item, _inn: resolvedInn, _idx: idx })),
      };
    }
    if (!resolvedInn && state.program === "palliative") {
      const opioidInns = new Set(["морфін", "фентаніл", "трамадол", "бупренорфін", "метадон", "оксикодон", "налбуфін"]);
      const reimbItems = [];
      for (const [inn, list] of Object.entries(catalog)) {
        if (!opioidInns.has(inn) || !Array.isArray(list)) continue;
        for (const item of list) {
          if (item.reimb && item.reimb.length) {
            reimbItems.push({ ...item, _inn: inn, _idx: reimbItems.length });
          }
        }
      }
      if (reimbItems.length) {
        return {
          mode: "palliative",
          key: "__palliative__",
          title: t("catalogTitlePalliative"),
          items: reimbItems,
        };
      }
    }
    return null;
  }

  function renderDrugCatalog(resolvedInn) {
    const ctx = getCatalogContext(resolvedInn);
    if (!ctx) {
      els.catalogPanel.classList.remove("visible");
      els.catalogPanel.innerHTML = "";
      state.lastCatalogInn = "";
      state.selectedPres = null;
      return;
    }

    if (state.lastCatalogInn !== ctx.key) {
      state.lastCatalogInn = ctx.key;
      state.catalogFormFilter = "all";
      state.catalogCollapsed = true;
      state.selectedPres = null;
    }

    const items = ctx.items;
    const formCounts = {};
    let reimbCount = 0;
    for (const it of items) {
      formCounts[it.form_group] = (formCounts[it.form_group] || 0) + 1;
      if (it.reimb && it.reimb.length) reimbCount += 1;
    }
    const formGroups = Object.keys(formCounts);

    // Если активный фильтр формы не имеет элементов, сбрасываем на all
    if (
      state.catalogFormFilter !== "all" &&
      state.catalogFormFilter !== "reimb" &&
      !formCounts[state.catalogFormFilter]
    ) {
      state.catalogFormFilter = "all";
    }
    if (state.catalogFormFilter === "reimb" && !reimbCount) {
      state.catalogFormFilter = "all";
    }

    const filtered = items.filter((it) => {
      if (state.catalogFormFilter === "all") return true;
      if (state.catalogFormFilter === "reimb") return Boolean(it.reimb && it.reimb.length);
      return it.form_group === state.catalogFormFilter;
    });

    const formNames = I18N[state.lang].formGroups;
    const showFilters = formGroups.length > 1 || (reimbCount > 0 && reimbCount < items.length);
    const filtersHtml = showFilters
      ? `<div class="catalog-filters">
           <button type="button" class="catalog-filter-btn${state.catalogFormFilter === "all" ? " active" : ""}" data-form="all">${escapeHtml(t("catalogAllForms"))} (${items.length})</button>
           ${
             reimbCount > 0 && reimbCount < items.length
               ? `<button type="button" class="catalog-filter-btn reimb-chip${state.catalogFormFilter === "reimb" ? " active" : ""}" data-form="reimb">${escapeHtml(t("catalogReimbOnly"))} (${reimbCount})</button>`
               : ""
           }
           ${formGroups
             .map(
               (fg) =>
                 `<button type="button" class="catalog-filter-btn${state.catalogFormFilter === fg ? " active" : ""}" data-form="${escapeHtml(fg)}">${escapeHtml(formNames[fg] || fg)} (${formCounts[fg]})</button>`
             )
             .join("")}
         </div>`
      : "";

    const selBarHtml = state.selectedPres
      ? `<div class="catalog-selected-bar">
           <span>${t("catalogSelectedHint", formatPresentationLabel(state.selectedPres))}</span>
           <button type="button" class="catalog-selected-clear" id="catalog-clear-sel">${escapeHtml(t("catalogClearSel"))}</button>
         </div>`
      : `<div class="catalog-note" style="margin:0 0 10px">${escapeHtml(t("catalogClickHint"))}</div>`;

    const cardsHtml = filtered
      .map((it) => {
        const isSel =
          state.selectedPres &&
          state.selectedPres.reg === it.reg &&
          state.selectedPres.brand === it.brand &&
          state.selectedPres.dosage === it.dosage;

        let reimbHtml = "";
        if (it.reimb && it.reimb.length) {
          const freePacks = it.reimb.filter((r) => r.free);
          const copayPacks = it.reimb.filter((r) => !r.free);
          const badges = [];
          if (freePacks.length) {
            const qtys = freePacks.map((r) => `№${r.qty}`).filter((v, i, a) => a.indexOf(v) === i).join(", ");
            badges.push(`<span class="reimb-badge free">${escapeHtml(t("reimbFree"))}${qtys ? ` · ${escapeHtml(qtys)}` : ""}</span>`);
          }
          for (const cp of copayPacks.slice(0, 2)) {
            badges.push(
              `<span class="reimb-badge copay">${escapeHtml(t("reimbCopay", formatUah(cp.copay)))} · №${cp.qty} (${escapeHtml(t("reimbRetail", formatUah(cp.retail)))})</span>`
            );
          }
          reimbHtml = `<div class="drug-reimb-row">${badges.join("")}</div>`;
        }

        return `
          <button type="button" class="drug-item-card${isSel ? " selected" : ""}" data-pres-idx="${it._idx}" aria-pressed="${isSel ? "true" : "false"}">
            <div class="drug-item-top">
              <span class="drug-item-brand">${escapeHtml(it.brand)}</span>
              ${it.dosage ? `<span class="drug-item-dose">${escapeHtml(it.dosage)}</span>` : ""}
            </div>
            <div class="drug-item-meta">${escapeHtml(it.form)}${it.mfr ? ` · ${escapeHtml(it.mfr)}` : ""}</div>
            ${reimbHtml}
          </button>
        `;
      })
      .join("");

    els.catalogPanel.innerHTML = `
      <div class="catalog-head">
        <div class="catalog-title-wrap">
          <h2 class="catalog-title">${escapeHtml(ctx.title)}</h2>
          <span class="catalog-count">${items.length}</span>
        </div>
        <button type="button" class="catalog-toggle-btn" id="catalog-toggle-btn">
          ${escapeHtml(state.catalogCollapsed ? t("catalogShow", items.length) : t("catalogHide"))}
        </button>
      </div>
      <div class="catalog-body${state.catalogCollapsed ? " collapsed" : ""}">
        ${filtersHtml}
        ${selBarHtml}
        <div class="catalog-grid">${cardsHtml}</div>
        <p class="catalog-note">${escapeHtml(t("catalogNote"))}</p>
      </div>
    `;
    els.catalogPanel.classList.add("visible");
  }

  function buildGoogleRouteUrl(p) {
    if (p && p.lat && p.lng) {
      return `https://www.google.com/maps/dir/?api=1&destination=${p.lat},${p.lng}`;
    }
    return `https://www.google.com/maps/dir/?api=1&destination=${encodeURIComponent((p && p.address) || "")}`;
  }

  function formatCopyMessageForCard(p, resolvedInn) {
    const isUk = state.lang === "uk";
    const lines = [
      t("copyHeaderSingle"),
      `${p.name} (${formatTitleCase(p.entity)})`,
      `${isUk ? "Адреса" : "Адрес"}: ${formatTitleCase(p.address)}`,
    ];
    if (p.phone) {
      lines.push(`Телефон: ${p.phone}`);
    }
    if (p.hours) {
      lines.push(`${isUk ? "Графік роботи" : "График работы"}: ${p.hours}`);
    }
    lines.push(`Маршрут (Google Maps): ${buildGoogleRouteUrl(p)}`);
    if (state.selectedPres) {
      lines.push(`${isUk ? "Препарат" : "Препарат"}: ${formatPresentationLabel(state.selectedPres)}`);
      if (state.selectedPres.reimb && state.selectedPres.reimb.length) {
        lines.push(`${isUk ? "Реімбурсація" : "Реимбурсация"}: ${formatReimbShort(state.selectedPres.reimb)}`);
      }
    }
    const stat = resolvedInn ? getInnStat(p, resolvedInn) : null;
    if (stat) {
      const cntPart = stat.cnt > 0 ? ` (${stat.cnt} ${isUk ? "відпусків за 90 дн." : "отпусков за 90 дн."}${stat.last ? `, ${isUk ? "останній" : "последний"} — ${formatDateUa(stat.last)}` : ""})` : "";
      lines.push(
        isUk
          ? `За даними НСЗУ аптека відпускала «${resolvedInn}»${cntPart}.`
          : `По данным НСЗУ аптека отпускала «${resolvedInn}»${cntPart}.`
      );
    }
    lines.push("", t("copyFooter"));
    return lines.join("\n");
  }

  function formatCopyMessageForList(items, resolvedInn) {
    const isUk = state.lang === "uk";
    const top = items.slice(0, 5);
    const drugLabel = state.selectedPres ? formatPresentationLabel(state.selectedPres) : (state.drugQuery.trim() || resolvedInn);
    const lines = [t("copyHeaderList", state.cityQuery.trim(), drugLabel), ""];
    if (state.selectedPres && state.selectedPres.reimb && state.selectedPres.reimb.length) {
      lines.push(`${isUk ? "Програма" : "Программа"}: ${formatReimbShort(state.selectedPres.reimb)}`, "");
    }
    top.forEach((p, idx) => {
      const dist = typeof p.distanceKm === "number" ? ` (~${t("distanceKm", p.distanceKm)})` : "";
      lines.push(`${idx + 1}. ${p.name}${dist}`);
      lines.push(`   ${formatTitleCase(p.address)}`);
      if (p.phone) lines.push(`   Тел.: ${p.phone}`);
      if (p.hours) lines.push(`   ${isUk ? "Графік" : "График"}: ${p.hours}`);
      lines.push(`   Маршрут: ${buildGoogleRouteUrl(p)}`);
      lines.push("");
    });
    lines.push(t("copyFooter"));
    return lines.join("\n");
  }

  function renderLicenseMeta(p) {
    if (!p.license || !p.license.exp) {
      return t("licenseVerified");
    }
    const todayIso = new Date().toISOString().slice(0, 10);
    if (p.license.exp >= todayIso) {
      return t("licenseValid", formatDateUa(p.license.exp));
    }
    return t("licenseExtended");
  }

  function renderCards(results, resolvedInn) {
    if (!results.length) {
      els.cardsList.innerHTML = `
        <div class="empty-state">
          <h3>${escapeHtml(t("emptyTitle"))}</h3>
          <p>${escapeHtml(t("emptyDesc"))}</p>
        </div>
      `;
      els.loadMoreWrap.style.display = "none";
      return;
    }

    const slice = results.slice(0, state.visibleCount);
    const html = slice
      .map((p) => {
        const cnt = programCount(p);
        const statusClass = p.active ? "status-active" : "status-inactive";
        const statusText = p.active ? t("statusActive", cnt) : t("statusInactive");
        const distBadge =
          typeof p.distanceKm === "number"
            ? `<span class="status-badge distance-badge">${escapeHtml(t("distanceKm", p.distanceKm))}</span>`
            : "";

        const routeUrl = buildGoogleRouteUrl(p);

        const phoneHtml = p.phone
          ? `<a class="pharmacy-phone-link" href="tel:${escapeHtml(p.phone)}">
               <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>
               ${escapeHtml(formatPhone(p.phone))}
             </a>`
          : `<span class="pharmacy-entity">${escapeHtml(t("noPhone"))}</span>`;

        const innStat = resolvedInn ? getInnStat(p, resolvedInn) : null;
        const innHighlightHtml =
          innStat && innStat.cnt > 0
            ? `<div class="inn-highlight-bar">${t("innHighlight", resolvedInn, innStat.cnt, formatDateUa(innStat.last))}</div>`
            : "";

        const hoursText = p.hours ? p.hours : t("hoursCheckPhone");
        const hoursHtml = `<span class="meta-item">
               <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
               <span>${escapeHtml(hoursText)}</span>
               ${p.hours && p.open_weekend ? `<span class="hours-weekend">${escapeHtml(t("weekendOpen"))}</span>` : ""}
             </span>`;

        const innsHtml =
          p.inns && p.inns.length
            ? `<div class="inns-row">
                 <span class="inns-label">${escapeHtml(t("innsLabel"))}</span>
                 ${p.inns
                   .map((inn) => {
                     const matched = resolvedInn && inn === resolvedInn ? " matched" : "";
                     const st = p.inn_stats && p.inn_stats[inn];
                     const cntSpan = st && st.cnt > 0 ? `<span class="inn-cnt">· ${st.cnt}</span>` : "";
                     return `<button type="button" class="inn-tag${matched}" data-inn="${escapeHtml(inn)}">${escapeHtml(inn)}${cntSpan}</button>`;
                   })
                   .join("")}
               </div>`
            : "";

        return `
          <article class="pharmacy-card" data-id="${p.id}">
            <div class="card-top">
              <div class="card-title-block">
                <h2 class="pharmacy-name">${escapeHtml(p.name || formatTitleCase(p.entity))}</h2>
                <div class="pharmacy-entity">${escapeHtml(formatTitleCase(p.entity))}${p.edrpou ? ` · ЄДРПОУ ${escapeHtml(p.edrpou)}` : ""}</div>
              </div>
              <div class="badges-group">
                ${distBadge}
                <span class="status-badge ${statusClass}">${escapeHtml(statusText)}</span>
              </div>
            </div>

            <div class="card-body">
              <div class="pharmacy-address">
                <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z" />
                  <circle cx="12" cy="10" r="3" />
                </svg>
                <span>${escapeHtml(formatTitleCase(p.address))}</span>
              </div>
              ${phoneHtml}
            </div>

            ${innHighlightHtml}

            <div class="meta-details">
              ${hoursHtml}
              <span class="meta-item">· ${escapeHtml(renderLicenseMeta(p))}</span>
              ${p.last_date ? `<span class="meta-item">· ${escapeHtml(t("lastDispensed", formatDateUa(p.last_date)))}</span>` : ""}
            </div>

            ${innsHtml}

            <div class="card-actions">
              ${
                p.phone
                  ? `<a class="btn btn-primary btn-sm" href="tel:${escapeHtml(p.phone)}">${escapeHtml(t("btnCall"))}</a>`
                  : ""
              }
              <a class="btn btn-secondary btn-sm" href="${routeUrl}" target="_blank" rel="noopener noreferrer">${escapeHtml(t("btnRoute"))}</a>
              <button type="button" class="btn btn-secondary btn-sm copy-card-btn" data-id="${p.id}">${escapeHtml(t("btnCopyOne"))}</button>
            </div>
          </article>
        `;
      })
      .join("");

    els.cardsList.innerHTML = html;

    if (results.length > state.visibleCount) {
      els.loadMoreWrap.style.display = "block";
      els.loadMoreBtn.textContent = `${t("loadMore")} (${results.length - state.visibleCount})`;
    } else {
      els.loadMoreWrap.style.display = "none";
    }
  }

  // Интерактивная карта Google Maps
  function applyGoogleTileLayer() {
    if (!state.map) return;
    if (state.tileLayer) {
      state.map.removeLayer(state.tileLayer);
    }
    const gHl = state.lang === "uk" ? "uk" : "ru";
    state.tileLayer = L.tileLayer(`https://mt{s}.google.com/vt/lyrs=m&x={x}&y={y}&z={z}&hl=${gHl}`, {
      subdomains: ["0", "1", "2", "3"],
      attribution: "&copy; Google Maps",
      maxZoom: 20,
    }).addTo(state.map);
  }

  function ensureMap() {
    if (typeof window.L === "undefined") return;
    if (!state.map) {
      state.map = L.map("pharmacy-map", { scrollWheelZoom: false }).setView([49.0, 31.4], 6);
      applyGoogleTileLayer();
      state.markersLayer = L.layerGroup().addTo(state.map);
    }
  }

  function updateMap(results) {
    if (state.view !== "map") return;
    ensureMap();
    if (!state.map || !state.markersLayer) return;

    state.markersLayer.clearLayers();
    const bounds = [];

    for (const p of results.slice(0, 350)) {
      if (!p.lat || !p.lng) continue;
      const color = p.active ? "#0e6258" : "#c47d17";
      const marker = L.circleMarker([p.lat, p.lng], {
        radius: 8,
        fillColor: color,
        color: "#ffffff",
        weight: 2,
        opacity: 1,
        fillOpacity: 0.94,
      });
      const routeUrl = buildGoogleRouteUrl(p);
      marker.bindPopup(`
        <div style="font-family:Manrope,sans-serif;max-width:250px;line-height:1.45">
          <strong style="font-size:14px">${escapeHtml(p.name)}</strong><br/>
          <span style="color:#4a5e5a;font-size:12px">${escapeHtml(formatTitleCase(p.address))}</span><br/>
          <span style="color:#4a5e5a;font-size:11.5px;display:inline-block;margin-top:3px">${escapeHtml(p.hours || t("hoursCheckPhone"))}</span><br/>
          ${p.phone ? `<a href="tel:${escapeHtml(p.phone)}" style="font-weight:700;color:#0e6258;display:inline-block;margin-top:6px">${escapeHtml(formatPhone(p.phone))}</a><br/>` : ""}
          <a href="${routeUrl}" target="_blank" rel="noopener noreferrer" style="display:inline-block;margin-top:7px;padding:5px 10px;border-radius:6px;background:#0e6258;color:#ffffff;font-size:12px;font-weight:600;text-decoration:none">${escapeHtml(t("btnRouteGoogle"))} &rarr;</a>
        </div>
      `);
      marker.addTo(state.markersLayer);
      bounds.push([p.lat, p.lng]);
    }

    setTimeout(() => {
      state.map.invalidateSize();
      if (bounds.length === 1) {
        state.map.setView(bounds[0], 15);
      } else if (bounds.length > 1) {
        state.map.fitBounds(bounds, { padding: [36, 36], maxZoom: 13 });
      }
    }, 60);
  }

  function hasDuplicateCityKey(loc) {
    if (!loc || loc.type === "oblast") return false;
    let hits = 0;
    for (let i = 0; i < state.cityIndex.length; i += 1) {
      const it = state.cityIndex[i];
      if (it.type !== "oblast" && it.key === loc.key) {
        hits += 1;
        if (hits > 1) return true;
      }
    }
    return false;
  }

  function syncUrlParams() {
    const params = new URLSearchParams(window.location.search);
    if (state.cityQuery.trim()) params.set("city", state.cityQuery.trim());
    else params.delete("city");

    if (state.selectedLocation && hasDuplicateCityKey(state.selectedLocation) && state.selectedLocation.oblast) {
      params.set("obl", state.selectedLocation.oblast);
    } else {
      params.delete("obl");
    }

    if (state.drugQuery.trim()) params.set("drug", state.drugQuery.trim());
    else params.delete("drug");

    if (state.program !== "retail") params.set("prog", state.program);
    else params.delete("prog");

    if (state.lang !== "ru") params.set("lang", state.lang);
    else params.delete("lang");

    const qs = params.toString();
    const newUrl = qs ? `${window.location.pathname}?${qs}` : window.location.pathname;
    window.history.replaceState(null, "", newUrl);
  }

  function updateQuickDrugChips(resolvedInn) {
    els.quickDrugs.querySelectorAll(".chip").forEach((chip) => {
      chip.classList.toggle("active", Boolean(resolvedInn && chip.dataset.drug === resolvedInn));
    });
  }

  function render() {
    if (!state.data) return;

    els.cityClear.classList.toggle("visible", state.cityQuery.length > 0);
    els.drugClear.classList.toggle("visible", state.drugQuery.length > 0);

    const { results, noticeHtml, scopeLabel, resolvedInn } = computeResults();
    state.lastRendered = results;

    els.resultsSummary.innerHTML = t("foundSummary", results.length, scopeLabel || (resolvedInn ? resolvedInn : ""));
    if (noticeHtml) {
      els.noticeBanner.innerHTML = noticeHtml;
      els.noticeBanner.classList.add("visible");
    } else {
      els.noticeBanner.classList.remove("visible");
    }

    updateQuickDrugChips(resolvedInn);
    renderDrugCatalog(resolvedInn);
    renderCards(results, resolvedInn);
    updateMap(results);
    syncUrlParams();
  }

  let committedCity = "";
  let committedDrug = "";

  function closeCitySuggestions() {
    els.citySuggestions.classList.remove("open");
    els.citySuggestions.innerHTML = "";
  }

  function closeDrugSuggestions() {
    els.drugSuggestions.classList.remove("open");
    els.drugSuggestions.innerHTML = "";
  }

  function matchCitySuggestions(qPhon, limit) {
    const t0 = [];
    const t1 = [];
    const t2 = [];
    const tokens = qPhon.split(" ").filter(Boolean);
    const multi = tokens.length >= 2;
    const firstTok = tokens[0] || "";
    const restToks = tokens.slice(1);
    const list = state.cityIndex;

    for (let i = 0; i < list.length; i += 1) {
      const item = list[i];
      const k = item.key;
      const alts = item.altKeys;

      if (k === qPhon || (alts && alts.includes(qPhon))) {
        if (t0.length < limit) t0.push(item);
        continue;
      }
      if (k.startsWith(qPhon) || (alts && alts.some((ak) => ak.startsWith(qPhon)))) {
        if (t1.length < limit) t1.push(item);
        continue;
      }
      if (multi) {
        const nameHit = k.startsWith(firstTok) || (alts && alts.some((ak) => ak.startsWith(firstTok)));
        if (nameHit && item.subKey && restToks.every((tk) => item.subKey.includes(tk))) {
          if (t1.length < limit) t1.push(item);
          continue;
        }
      }
      if (qPhon.length >= 2 && t2.length < limit) {
        if (k.includes(qPhon) || (alts && alts.some((ak) => ak.includes(qPhon)))) {
          t2.push(item);
        }
      }
    }
    return [...t0, ...t1, ...t2].slice(0, limit);
  }

  // Автодополнение городов и областей
  function renderCitySuggestions() {
    const q = els.cityInput.value.trim();
    if (!q || (committedCity && q === committedCity)) {
      closeCitySuggestions();
      return;
    }
    const qPhon = phoneticKey(q);
    if (!qPhon) {
      closeCitySuggestions();
      return;
    }

    const matches = matchCitySuggestions(qPhon, 10);

    if (!matches.length) {
      closeCitySuggestions();
      return;
    }

    els.citySuggestions.innerHTML = matches
      .map((item) => {
        const sub =
          item.type === "oblast"
            ? t("suggestionOblast")
            : item.type === "extra_city"
            ? `${item.sub} · ${t("suggestionNearbyCity")}`
            : item.sub;
        const badge = item.count > 0 ? `<span class="suggestion-count">${item.retailCount || item.count}</span>` : "";
        return `
          <li class="suggestion-item" role="option" data-idx="${item._idx}" data-value="${escapeHtml(item.label)}">
            <div>
              <span class="suggestion-main">${escapeHtml(item.label)}</span>
              <span class="suggestion-sub">${escapeHtml(sub)}</span>
            </div>
            ${badge}
          </li>
        `;
      })
      .join("");
    els.citySuggestions.classList.add("open");
  }

  // Автодополнение препаратов / МНН
  function renderDrugSuggestions() {
    const q = els.drugInput.value.trim();
    if (!q || (committedDrug && q === committedDrug)) {
      closeDrugSuggestions();
      return;
    }
    const qPhon = phoneticKey(q);
    const matches = state.innsMeta
      .filter((item) => {
        if (phoneticKey(item.inn).includes(qPhon)) return true;
        return (item.synonyms || []).some((s) => phoneticKey(s).includes(qPhon));
      })
      .slice(0, 7);

    if (!matches.length) {
      closeDrugSuggestions();
      return;
    }

    els.drugSuggestions.innerHTML = matches
      .map((item) => {
        const synPreview = (item.synonyms || []).slice(0, 4).join(", ");
        return `
          <li class="suggestion-item" role="option" data-inn="${escapeHtml(item.inn)}">
            <div>
              <span class="suggestion-main">${escapeHtml(item.inn)}</span>
              <span class="suggestion-sub">${escapeHtml(synPreview || t("suggestionDrug"))}</span>
            </div>
            <span class="suggestion-count">${item.count}</span>
          </li>
        `;
      })
      .join("");
    els.drugSuggestions.classList.add("open");
  }

  function applyCitySuggestionEl(li) {
    if (!li) return;
    const idx = Number(li.dataset.idx);
    const loc = !Number.isNaN(idx) ? state.cityIndex[idx] : null;
    const val = loc ? loc.label : li.dataset.value;
    if (!val) return;
    els.cityInput.value = val;
    state.cityQuery = val;
    state.selectedLocation = loc;
    state.urlOblast = loc && loc.oblast ? loc.oblast : "";
    state.userCoords = null;
    state.visibleCount = 30;
  }

  function bindEvents() {
    els.langUk.addEventListener("click", () => {
      state.lang = "uk";
      applyLanguage();
    });
    els.langRu.addEventListener("click", () => {
      state.lang = "ru";
      applyLanguage();
    });

    els.cityInput.addEventListener("input", () => {
      committedCity = "";
      state.cityQuery = els.cityInput.value;
      state.selectedLocation = null;
      state.urlOblast = "";
      state.userCoords = null;
      state.visibleCount = 30;
      renderCitySuggestions();
      render();
    });

    els.cityInput.addEventListener("focus", renderCitySuggestions);

    els.cityInput.addEventListener("keydown", (e) => {
      if (e.key !== "Enter") return;
      e.preventDefault();
      const first = els.citySuggestions.classList.contains("open") && els.citySuggestions.querySelector(".suggestion-item");
      if (first) applyCitySuggestionEl(first);
      committedCity = els.cityInput.value.trim();
      closeCitySuggestions();
      render();
      els.cityInput.blur();
      setTimeout(() => {
        closeCitySuggestions();
        els.cityInput.blur();
      }, 0);
    });

    els.cityClear.addEventListener("click", () => {
      committedCity = "";
      els.cityInput.value = "";
      state.cityQuery = "";
      state.selectedLocation = null;
      state.urlOblast = "";
      state.userCoords = null;
      state.visibleCount = 30;
      closeCitySuggestions();
      render();
      els.cityInput.focus();
    });

    els.citySuggestions.addEventListener("click", (e) => {
      const li = e.target.closest(".suggestion-item");
      if (!li) return;
      applyCitySuggestionEl(li);
      committedCity = els.cityInput.value.trim();
      closeCitySuggestions();
      render();
    });

    els.drugInput.addEventListener("input", () => {
      committedDrug = "";
      state.drugQuery = els.drugInput.value;
      state.selectedInn = "";
      state.visibleCount = 30;
      renderDrugSuggestions();
      render();
    });

    els.drugInput.addEventListener("focus", renderDrugSuggestions);

    els.drugInput.addEventListener("keydown", (e) => {
      if (e.key !== "Enter") return;
      e.preventDefault();
      const first = els.drugSuggestions.classList.contains("open") && els.drugSuggestions.querySelector(".suggestion-item");
      if (first && first.dataset.inn) {
        els.drugInput.value = first.dataset.inn;
        state.drugQuery = first.dataset.inn;
        state.selectedInn = first.dataset.inn;
        state.visibleCount = 30;
      }
      committedDrug = els.drugInput.value.trim();
      closeDrugSuggestions();
      render();
      els.drugInput.blur();
      setTimeout(() => {
        closeDrugSuggestions();
        els.drugInput.blur();
      }, 0);
    });

    els.drugClear.addEventListener("click", () => {
      committedDrug = "";
      els.drugInput.value = "";
      state.drugQuery = "";
      state.selectedInn = "";
      state.selectedPres = null;
      state.visibleCount = 30;
      closeDrugSuggestions();
      render();
      els.drugInput.focus();
    });

    els.drugSuggestions.addEventListener("click", (e) => {
      const li = e.target.closest(".suggestion-item");
      if (!li) return;
      const inn = li.dataset.inn;
      els.drugInput.value = inn;
      state.drugQuery = inn;
      state.selectedInn = inn;
      committedDrug = inn.trim();
      state.visibleCount = 30;
      closeDrugSuggestions();
      render();
    });

    els.quickDrugs.addEventListener("click", (e) => {
      const btn = e.target.closest(".chip");
      if (!btn) return;
      els.citySuggestions.classList.remove("open");
      els.drugSuggestions.classList.remove("open");
      const inn = btn.dataset.drug;
      if (state.selectedInn === inn || resolveDrugInn(state.drugQuery) === inn) {
        state.drugQuery = "";
        state.selectedInn = "";
        state.selectedPres = null;
        els.drugInput.value = "";
      } else {
        state.drugQuery = inn;
        state.selectedInn = inn;
        els.drugInput.value = inn;
      }
      state.visibleCount = 30;
      render();
    });

    els.catalogPanel.addEventListener("click", (e) => {
      const toggleBtn = e.target.closest("#catalog-toggle-btn");
      if (toggleBtn) {
        state.catalogCollapsed = !state.catalogCollapsed;
        const resolvedInn = state.selectedInn || resolveDrugInn(state.drugQuery);
        renderDrugCatalog(resolvedInn);
        return;
      }
      const clearBtn = e.target.closest("#catalog-clear-sel");
      if (clearBtn) {
        state.selectedPres = null;
        const resolvedInn = state.selectedInn || resolveDrugInn(state.drugQuery);
        renderDrugCatalog(resolvedInn);
        return;
      }
      const filterBtn = e.target.closest(".catalog-filter-btn");
      if (filterBtn) {
        state.catalogFormFilter = filterBtn.dataset.form || "all";
        const resolvedInn = state.selectedInn || resolveDrugInn(state.drugQuery);
        renderDrugCatalog(resolvedInn);
        return;
      }
      const cardBtn = e.target.closest(".drug-item-card");
      if (cardBtn) {
        const resolvedInn = state.selectedInn || resolveDrugInn(state.drugQuery);
        const ctx = getCatalogContext(resolvedInn);
        if (!ctx) return;
        const idx = Number(cardBtn.dataset.presIdx);
        const picked = ctx.items[idx];
        if (!picked) return;
        if (
          state.selectedPres &&
          state.selectedPres.reg === picked.reg &&
          state.selectedPres.brand === picked.brand &&
          state.selectedPres.dosage === picked.dosage
        ) {
          state.selectedPres = null;
        } else {
          state.selectedPres = picked;
        }
        renderDrugCatalog(resolvedInn);
      }
    });

    els.programSelect.addEventListener("change", () => {
      state.program = els.programSelect.value;
      state.catalogCollapsed = true;
      state.visibleCount = 30;
      render();
    });

    els.activeOnlyCheckbox.addEventListener("change", () => {
      state.activeOnly = els.activeOnlyCheckbox.checked;
      state.visibleCount = 30;
      render();
    });

    els.geoBtn.addEventListener("click", () => {
      if (!navigator.geolocation) {
        showToast(t("geoDenied"));
        return;
      }
      const span = els.geoBtn.querySelector("span");
      const orig = span.textContent;
      span.textContent = t("geoSearching");
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          span.textContent = orig;
          state.userCoords = { lat: pos.coords.latitude, lng: pos.coords.longitude };
          state.cityQuery = "";
          els.cityInput.value = "";
          state.visibleCount = 30;
          render();
        },
        () => {
          span.textContent = orig;
          showToast(t("geoDenied"));
        },
        { timeout: 8000 }
      );
    });

    els.viewListBtn.addEventListener("click", () => {
      state.view = "list";
      els.viewListBtn.classList.add("active");
      els.viewListBtn.setAttribute("aria-selected", "true");
      els.viewMapBtn.classList.remove("active");
      els.viewMapBtn.setAttribute("aria-selected", "false");
      els.mapWrapper.classList.remove("visible");
    });

    els.viewMapBtn.addEventListener("click", () => {
      state.view = "map";
      els.viewMapBtn.classList.add("active");
      els.viewMapBtn.setAttribute("aria-selected", "true");
      els.viewListBtn.classList.remove("active");
      els.viewListBtn.setAttribute("aria-selected", "false");
      els.mapWrapper.classList.add("visible");
      updateMap(state.lastRendered);
    });

    els.loadMoreBtn.addEventListener("click", () => {
      state.visibleCount += 30;
      render();
    });

    els.cardsList.addEventListener("click", async (e) => {
      const innBtn = e.target.closest(".inn-tag");
      if (innBtn && innBtn.dataset.inn) {
        const inn = innBtn.dataset.inn;
        state.drugQuery = inn;
        state.selectedInn = inn;
        els.drugInput.value = inn;
        state.visibleCount = 30;
        render();
        return;
      }
      const btn = e.target.closest(".copy-card-btn");
      if (!btn) return;
      const id = Number(btn.dataset.id);
      const item = state.lastRendered.find((p) => p.id === id);
      if (!item) return;
      const resolvedInn = state.selectedInn || resolveDrugInn(state.drugQuery);
      const ok = await copyToClipboard(formatCopyMessageForCard(item, resolvedInn));
      if (ok) showToast(t("toastCopiedCard"));
    });

    els.copyListBtn.addEventListener("click", async () => {
      if (!state.lastRendered.length) {
        showToast(t("toastNothingToCopy"));
        return;
      }
      const resolvedInn = state.selectedInn || resolveDrugInn(state.drugQuery);
      const ok = await copyToClipboard(formatCopyMessageForList(state.lastRendered, resolvedInn));
      if (ok) showToast(t("toastCopiedList"));
    });

    els.copyLinkBtn.addEventListener("click", async () => {
      syncUrlParams();
      const ok = await copyToClipboard(window.location.href);
      if (ok) showToast(t("toastCopiedLink"));
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        els.citySuggestions.classList.remove("open");
        els.drugSuggestions.classList.remove("open");
      }
    });

    document.addEventListener("click", (e) => {
      if (!e.target.closest(".field-group")) {
        els.citySuggestions.classList.remove("open");
        els.drugSuggestions.classList.remove("open");
      }
    });
  }

  async function init() {
    const params = new URLSearchParams(window.location.search);
    if (params.get("embed") === "1") {
      document.body.classList.add("embed-mode");
    }
    if (params.get("lang") === "uk") {
      state.lang = "uk";
    }
    if (params.get("city")) {
      state.cityQuery = params.get("city");
      els.cityInput.value = state.cityQuery;
    }
    if (params.get("obl")) {
      state.urlOblast = params.get("obl");
    }
    if (params.get("drug")) {
      state.drugQuery = params.get("drug");
      els.drugInput.value = state.drugQuery;
    }
    if (params.get("prog") && ["retail", "palliative", "cannabis", "all"].includes(params.get("prog"))) {
      state.program = params.get("prog");
      els.programSelect.value = state.program;
    }

    bindEvents();
    applyLanguage();

    try {
      const resp = await fetch("./data/pharmacies.json", { cache: "no-cache" });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      state.data = await resp.json();
      if (window.__UA_SETTLEMENTS__) {
        state.uaSettlements = window.__UA_SETTLEMENTS__;
      } else {
        try {
          const sResp = await fetch("./data/ua-settlements.json");
          if (sResp.ok) state.uaSettlements = await sResp.json();
        } catch (_) {
          // fallback to EXTRA_SETTLEMENTS
        }
      }
      state.pharmacies = state.data.pharmacies || [];
      state.innsMeta = state.data.meta.inns || [];
      state.drugCatalog = state.data.meta.drug_catalog || {};
      buildIndexes();
      applyLanguage();
    } catch (err) {
      console.error("Failed to load pharmacies.json:", err);
      els.resultsSummary.textContent = t("loadError");
    }
  }

  init();
})();
