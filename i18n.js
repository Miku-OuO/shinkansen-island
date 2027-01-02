// 介面語言：中文（原本的文字）、日本語、English。選擇存在這個瀏覽器（localStorage si_lang），第一次依瀏覽器語言。
// 做法：其他檔案的介面文字都照舊寫中文，這個檔案在 ja/en 時把畫面上的中文換掉，所以改別的檔案不用碰翻譯。
//   1. 頁面文字：MutationObserver 看到新的文字或 title／aria-label／placeholder／alt 就翻。
//   2. 地圖 canvas：fillText／strokeText／measureText 只翻「接在頁面上」的 canvas；3D 世界裡的貼圖（站名板、車內標示、駕駛台儀表）保持日文原樣。
//   3. 翻譯表：E 是整句對照 { 中文: [日文, 英文] }；P 是句型，{0} {1} 是會變的部分（站名、車次、數字），會再各自翻譯。
//      站名用 stnames.json 的日文漢字與羅馬字（英文去掉長音符號，跟 JR 官網一樣），列車名用羅馬字。
//   新增介面文字時：在 E 或 P 加一行就好；沒加的會照中文顯示。網址加 ?lang=en（或 ja、zh）可以直接試。
//   window.SKI18N.missing() 列出這次看到但沒翻到的文字（ja/en 時）。
(() => {
  const KEY = 'si_lang', LANGS = ['zh', 'ja', 'en'];
  const pick = () => {
    try { const q = new URLSearchParams(location.search).get('lang'); if (LANGS.includes(q)) return q; } catch (e) { }
    try { const v = localStorage.getItem(KEY); if (LANGS.includes(v)) return v; } catch (e) { }
    for (const l of (navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ''])) {
      const s = String(l).toLowerCase(); if (s.startsWith('zh')) return 'zh'; if (s.startsWith('ja')) return 'ja'; if (s.startsWith('en')) return 'en'; }
    return 'en';
  };
  const LANG = pick(), I = LANG === 'ja' ? 0 : 1;
  const set = l => { if (!LANGS.includes(l)) return; try { localStorage.setItem(KEY, l); } catch (e) { }
    try { const u = new URL(location.href); if (u.searchParams.has('lang')) { u.searchParams.delete('lang'); location.replace(u.href); return; } } catch (e) { }
    location.reload(); };

  // ---------- 翻譯表 ----------
  // 整句對照：{ 中文: [日本語, English] }
  const E = {
    // 頁面標題、上方按鈕
    '新幹線島｜全日本新幹線即時列車地圖': ['新幹線島｜全国新幹線リアルタイム列車マップ', 'Shinkansen Island | Live map of every Shinkansen in Japan'],
    '新幹線島': ['新幹線島', 'Shinkansen Island'],
    '新幹線列車地圖': ['新幹線列車マップ', 'Shinkansen train map'],
    '全日本 10 條路線': ['全国 10 路線', '10 lines across Japan'],
    '人來玩過': ['人が来場', 'visitors'],
    '人在線': ['人がオンライン', 'online now'],
    '載入時刻表…': ['時刻表を読み込み中…', 'Loading timetable…'],
    '隨機一班列車': ['ランダムに列車を選ぶ', 'Random train'],
    '觀看': ['追跡', 'Follow'],
    '放空': ['眺める', 'Chill'],
    '地圖方向：按一下切換北方朝上或日本直立': ['地図の向き：タップで北が上／日本を縦向きに切り替え', 'Map orientation: tap to switch between north-up and upright Japan'],
    '鋼琴配樂': ['ピアノBGM', 'Piano music'],
    '看全日本': ['日本全体を表示', 'Show all of Japan'],
    '全': ['全', 'All'],
    '車站列表': ['駅一覧', 'Station list'],
    '站': ['駅', 'Stn'],
    '設定：操作方向、靈敏度、走路速度、聲音、駕駛': ['設定：操作の向き・感度・歩く速さ・サウンド・運転', 'Settings: controls, sensitivity, walking speed, sound, driving'],
    '設定': ['設定', 'Settings'],
    '調度員模式：從指令所遠端操縱列車': ['指令員モード：指令所から列車を遠隔操作', 'Dispatcher mode: control trains remotely from a control center'],
    '調度': ['指令', 'Dispatch'],
    // 列車資訊卡、車站卡、指定時間
    '列車與沿線景色插圖': ['列車と沿線風景のイラスト', 'Illustration of the train and the scenery'],
    '關閉': ['閉じる', 'Close'],
    '時速': ['時速', 'Speed'],
    '里程': ['キロ程', 'Distance'],
    '終點到站': ['終点着', 'Terminal arr.'],
    '回到列車': ['列車に戻る', 'Back to train'],
    '3D 跟車': ['3Dで追う', 'Follow in 3D'],
    '選擇車站': ['駅を選ぶ', 'Choose a station'],
    '走進車站': ['駅に入る', 'Walk into the station'], '正在走進車站': ['駅に入っています', 'Walking into the station'],
    '指定時間': ['時刻指定', 'Set time'],
    '日期和時間': ['日付と時刻', 'Date and time'], '日期': ['日付', 'Date'], '時間': ['時刻', 'Time'],
    '看雪景': ['雪景色を見る', 'Snow view'], '坐到雪國的窗邊，一年四季都看得到': ['雪国の窓側の席へ。どの季節でも見られます', 'A window seat in snow country, any time of year'],
    '春': ['春', 'Spring'], '夏': ['夏', 'Summer'], '秋': ['秋', 'Autumn'], '冬': ['冬', 'Winter'], '回到現在': ['現在に戻る', 'Back to now'],
    '季節、日出日落和積雪會跟著日期變。今天以外的日期沒有即時天氣，用的是同一天的過去紀錄；積雪依氣象廳 1991–2020 年平均。平日、週六、週日／假日各用對應的時刻表。': ['季節、日の出・日の入り、積雪は日付に合わせて変わります。今日以外はライブ天気がないため、同じ日の過去の記録を使います。積雪は気象庁の1991〜2020年平年値によります。平日・土曜・日曜祝日はそれぞれの時刻表を使います。', 'The season, sunrise and sunset, and lying snow follow the date. Other days have no live weather, so the record of the same day in a past year is used; snow depth follows the Japan Meteorological Agency 1991–2020 normals. Weekday, Saturday and Sunday/holiday timetables are used for each day.'],
    '前往雪國的窗邊': ['雪国の窓側の席へ', 'To a window seat in snow country'], '浦佐・新潟縣魚沼盆地': ['浦佐・新潟県 魚沼盆地', 'Urasa, Uonuma Basin, Niigata'], '大曲・秋田縣仙北平野': ['大曲・秋田県 仙北平野', 'Omagari, Senboku Plain, Akita'], '長岡・新潟縣越後平野': ['長岡・新潟県 越後平野', 'Nagaoka, Echigo Plain, Niigata'], '米澤・山形縣置賜盆地': ['米沢・山形県 置賜盆地', 'Yonezawa, Okitama Basin, Yamagata'],
    '−1 小時': ['−1 時間', '−1 h'],
    '−10 分': ['−10 分', '−10 min'],
    '+10 分': ['+10 分', '+10 min'],
    '+1 小時': ['+1 時間', '+1 h'],
    '跳到這個時間': ['この時刻へ移動', 'Go to this time'],
    '現在': ['現在', 'Now'],
    '行駛中': ['運行中', 'Running:'],
    '班': ['本', 'trains'],
    '時刻：駅探；位置依時刻表推算，非即時 GPS；車型依備註與常態運用。航空照片、河川（向量圖磚加工）：國土地理院；3D 天氣：Open-Meteo；地圖：NASA；軌道：國土數值情報 N02；配樂：CC0 公眾授權錄音':
      ['時刻：駅探／位置は時刻表からの推定でGPSではありません／車両形式は備考と通常の運用から推定。航空写真・河川（ベクトルタイルを加工）：国土地理院／3D天気：Open-Meteo／地図：NASA／線路：国土数値情報 N02／BGM：CC0（パブリックドメイン）の録音',
        'Times: Ekitan. Positions are estimated from the timetable, not live GPS; train types follow notes and usual rosters. Aerial photos: GSI Japan; rivers: GSI Japan vector tiles, processed; 3D weather: Open-Meteo; map: NASA; track: National Land Numerical Information N02; music: CC0 public-domain recordings'],
    '平日時刻': ['平日ダイヤ', 'Weekday timetable'],
    '週六時刻': ['土曜ダイヤ', 'Saturday timetable'],
    '假日時刻': ['休日ダイヤ', 'Holiday timetable'],
    '時刻表載入失敗': ['時刻表の読み込みに失敗しました', 'Could not load the timetable'],
    '東海道新幹線 大致準點': ['東海道新幹線 おおむね平常運転', 'Tokaido Shinkansen: mostly on time'],
    '🎛 調度員遠端操縱中': ['🎛 指令員が遠隔操作中', '🎛 Remote-controlled by the dispatcher'],
    '前方沒有車站了': ['この先に駅はありません', 'No more stations ahead'],
    '暫停': ['一時停止', 'Pause'],
    '繼續': ['再生', 'Resume'],
    '即將發車': ['まもなく発車', 'Departing'],
    '未來 90 分鐘發車': ['今後90分の発車', 'Departures in the next 90 min'],
    '未來 90 分鐘沒有發車': ['今後90分は発車なし', 'No departures in the next 90 min'],
    '部分區間停駛': ['一部区間運休', 'Partly cancelled'],
    '今天停駛（JR東海公告）': ['本日運休（JR東海発表）', 'Cancelled today (JR Central notice)'],
    // 天氣
    '晴': ['晴れ', 'Clear'], '大致晴朗': ['おおむね晴れ', 'Mainly clear'], '局部多雲': ['晴れ時々曇り', 'Partly cloudy'], '陰': ['曇り', 'Overcast'],
    '霧': ['霧', 'Fog'], '毛毛雨': ['霧雨', 'Drizzle'], '凍雨': ['着氷性の雨', 'Freezing rain'], '小雨': ['小雨', 'Light rain'], '雨': ['雨', 'Rain'],
    '大雨': ['大雨', 'Heavy rain'], '小雪': ['小雪', 'Light snow'], '下雪': ['雪', 'Snow'], '大雪': ['大雪', 'Heavy snow'], '雪粒': ['霧雪', 'Snow grains'],
    '陣雨': ['にわか雨', 'Showers'], '強陣雨': ['強いにわか雨', 'Heavy showers'], '陣雪': ['にわか雪', 'Snow showers'], '強陣雪': ['強いにわか雪', 'Heavy snow showers'], '雷雨': ['雷雨', 'Thunderstorm'],
    '晴天': ['晴れ', 'Sunny'], '下雨': ['雨', 'Rain'],
    '即時天氣': ['ライブ天気', 'Live weather'],
    '附近沒有積雪': ['付近に積雪なし', 'no snow on the ground nearby'],
    '天氣讀取中': ['天気を取得中', 'Loading weather'], '地面下載中': ['地面を読み込み中', 'Loading the ground'],
    '切換天氣': ['天気を切り替え', 'Change weather'],
    // 配樂
    '巴哈《郭德堡變奏曲》詠嘆調': ['バッハ《ゴルトベルク変奏曲》アリア', 'Bach – Goldberg Variations: Aria'],
    '巴哈《郭德堡變奏曲》第 13 變奏': ['バッハ《ゴルトベルク変奏曲》第13変奏', 'Bach – Goldberg Variations: Variation 13'],
    '巴哈《郭德堡變奏曲》詠嘆調（反覆）': ['バッハ《ゴルトベルク変奏曲》アリア・ダ・カーポ', 'Bach – Goldberg Variations: Aria da capo'],
    '蕭邦〈夜曲〉作品 9 之 2': ['ショパン〈夜想曲〉作品9-2', 'Chopin – Nocturne Op. 9 No. 2'],
    '蕭邦〈夜曲〉作品 27 之 2': ['ショパン〈夜想曲〉作品27-2', 'Chopin – Nocturne Op. 27 No. 2'],
    '蕭邦〈夜曲〉作品 32 之 1': ['ショパン〈夜想曲〉作品32-1', 'Chopin – Nocturne Op. 32 No. 1'],
    '蕭邦〈夜曲〉作品 55 之 2': ['ショパン〈夜想曲〉作品55-2', 'Chopin – Nocturne Op. 55 No. 2'],
    '蕭邦〈夜曲〉作品 62 之 2': ['ショパン〈夜想曲〉作品62-2', 'Chopin – Nocturne Op. 62 No. 2'],
    '蕭邦〈雨滴〉前奏曲 作品 28 之 15': ['ショパン 前奏曲〈雨だれ〉作品28-15', 'Chopin – "Raindrop" Prelude Op. 28 No. 15'],
    '蕭邦〈圓舞曲〉作品 69 之 1': ['ショパン〈ワルツ〉作品69-1', 'Chopin – Waltz Op. 69 No. 1'],
    '石坂公美子 Kimiko Ishizaka': ['石坂公美子 Kimiko Ishizaka', 'Kimiko Ishizaka'],
    // 3D 載入
    '這個瀏覽器無法顯示 3D': ['このブラウザでは3Dを表示できません', "This browser can't show 3D"],
    '3D 載入失敗': ['3Dの読み込みに失敗しました', '3D failed to load'],
    '請開啟瀏覽器的硬體加速，或改用最新版 Chrome／Safari': ['ブラウザのハードウェアアクセラレーションを有効にするか、最新のChrome／Safariをお使いください', 'Turn on hardware acceleration, or use the latest Chrome or Safari'],
    '請檢查網路後再試一次': ['接続を確認して、もう一度お試しください', 'Check your connection and try again'],
    '在 5 秒內': ['5秒以内', 'Under 5 seconds'], '正在準備 3D 畫面': ['3D画面を準備しています', 'Getting the 3D view ready'],
    '超過 5 秒，先顯示已載入的部分': ['5秒を超えたので、読み込めた部分から表示します', 'Over 5 s, showing what has loaded so far'],
    '還在載入，點一下地圖可以取消': ['読み込み中です。地図をタップすると中止できます', 'Still loading. Tap the map to cancel'], '已取消': ['中止しました', 'Cancelled'],
    '有新版': ['新しいバージョンがあります', 'A new version is out'], '回到地圖後會自動更新': ['地図に戻ると自動で更新します', 'It loads by itself when you are back on the map'], '已更新到新版': ['新しいバージョンに更新しました', 'Updated to the new version'],
    '超過 5 秒': ['5秒超', 'Over 5 seconds'],
    'WebGL 無法使用': ['WebGLを使用できません', 'WebGL is not available'],
    // 路線
    '東海道': ['東海道', 'Tokaido'], '山陽': ['山陽', 'Sanyo'], '九州': ['九州', 'Kyushu'], '西九州': ['西九州', 'Nishi-Kyushu'], '東北': ['東北', 'Tohoku'],
    '北海道': ['北海道', 'Hokkaido'], '上越': ['上越', 'Joetsu'], '北陸': ['北陸', 'Hokuriku'],
    '北陸（東京～上越妙高）': ['北陸（東京～上越妙高）', 'Hokuriku (Tokyo–Joetsumyoko)'],
    '北陸（上越妙高～敦賀）': ['北陸（上越妙高～敦賀）', 'Hokuriku (Joetsumyoko–Tsuruga)'],
    '東海道、山陽新幹線': ['東海道・山陽新幹線', 'Tokaido and Sanyo Shinkansen'],
    'E7系／W7系': ['E7系／W7系', 'E7/W7 Series'],
    'N700系 7000/8000番台': ['N700系 7000/8000番台', 'N700 Series 7000/8000'],
    'N700S 8000番台': ['N700S 8000番台', 'N700S 8000 Series'],
    // 車輛基地
    '大井車両基地': ['大井車両基地', 'Oi Depot'], '博多車両基地': ['博多総合車両所', 'Hakata Depot'], '岡山車両基地': ['岡山車両基地', 'Okayama Depot'], '三島車両基地': ['三島車両所', 'Mishima Depot'], '東京新幹線車両ベース': ['東京新幹線車両センター', 'Tokyo Shinkansen Depot'], '鳥飼車両基地': ['鳥飼車両基地', 'Torikai Depot'],
    '敦賀車両基地': ['敦賀車両基地', 'Tsuruga Depot'], '川内新幹線車両センター': ['川内新幹線車両センター', 'Sendai (Kagoshima) Shinkansen Depot'],
    '新幹線総合車両ベース': ['新幹線総合車両センター', 'Shinkansen General Depot (Rifu)'], '新潟新幹線車両ベース': ['新潟新幹線車両センター', 'Niigata Shinkansen Depot'],
    '白山総合車両所': ['白山総合車両所', 'Hakusan General Depot'], '東海旅客鉄道 名古屋車両所': ['JR東海 名古屋車両所', 'JR Central Nagoya Depot'],
    '西九州新幹線 大村車両基地': ['西九州新幹線 大村車両基地', 'Omura Depot (Nishi-Kyushu Shinkansen)'], '長野新幹線車両ベース': ['長野新幹線車両センター', 'Nagano Shinkansen Depot'],
    '熊本総合車両所': ['熊本総合車両所', 'Kumamoto General Depot'], '盛岡新幹線車両ベース': ['盛岡新幹線車両センター', 'Morioka Shinkansen Depot'],
    '秋田総合車両ベース（南秋田）': ['秋田総合車両センター（南秋田）', 'Akita General Depot (Minami-Akita)'], '盛岡新幹線車両ベース (青森)': ['盛岡新幹線車両センター（青森）', 'Morioka Shinkansen Depot (Aomori)'],
    '函館新幹線総合車両所': ['函館新幹線総合車両所', 'Hakodate Shinkansen General Depot'], '小山新幹線車両ベース 那須電留基地': ['小山新幹線車両センター 那須電留線', 'Oyama Shinkansen Depot, Nasu sidings'],
    // 3D 畫面
    '倒轉': ['巻き戻し', 'Rewind'], '快轉': ['早送り', 'Fast-forward'], '音效': ['効果音', 'Sound'],
    '前一節': ['前の車両', 'Previous car'], '後一節': ['次の車両', 'Next car'], '全編成': ['全編成', 'Whole train'],
    '坐下': ['座る', 'Sit'], '起身': ['立つ', 'Stand up'], '起身走動': ['立って歩く', 'Stand up'], '移動搖桿': ['移動スティック', 'Move stick'], '回到地圖': ['地図に戻る', 'Back to map'],
    '地面：國土地理院航空照片｜建築道路：© OpenStreetMap／OpenFreeMap、國土交通省 PLATEAU｜天氣：Open-Meteo｜積雪、氣溫：氣象廳 1991–2020 年平均與 AMeDAS 觀測（站間為推估）｜上下車人數：國土數值情報（駅別乗降客数）｜延誤：JR東海「東海道新幹線旅客案内」｜高架與隧道依地形推算':
      ['地面：国土地理院 航空写真｜建物・道路：© OpenStreetMap／OpenFreeMap、国土交通省 PLATEAU｜天気：Open-Meteo｜積雪・気温：気象庁 1991〜2020年平年値とアメダス観測（地点間は推定）｜乗降客数：国土数値情報（駅別乗降客数）｜遅延：JR東海「東海道新幹線旅客案内」｜高架・トンネルは地形から推定',
        'Ground: GSI Japan aerial photos | Buildings & roads: © OpenStreetMap / OpenFreeMap, MLIT PLATEAU | Weather: Open-Meteo | Snow depth and temperature: JMA 1991–2020 normals and AMeDAS readings (estimated between stations) | Passenger counts: National Land Numerical Information | Delays: JR Central Tokaido Shinkansen info | Viaducts and tunnels estimated from terrain'],
    '空拍': ['空撮', 'Aerial'], '追車': ['追尾', 'Chase'], '側拍': ['側面', 'Side'], '駕駛室': ['運転台', 'Cab'], '車尾駕駛室': ['後部運転台', 'Rear cab'], '車廂內': ['車内', 'Inside'],
    '月台': ['ホーム', 'Platform'], '樓梯': ['階段', 'Stairs'], '剪票口內': ['改札内', 'Inside the gates'], '剪票口外大廳': ['改札外コンコース', 'Outside the gates'], '全景': ['全景', 'Overview'],
    '隧道中': ['トンネル内', 'In a tunnel'], '停放中': ['留置中', 'Parked'], '回送': ['回送', 'Not in service'],
    '駕駛': ['運転', 'Drive'], '結束駕駛': ['運転を終える', 'End driving'],
    '已結束駕駛，列車回到時刻表上的位置': ['運転を終了しました。列車は時刻表どおりの位置に戻ります', 'Driving ended. The train is back at its timetable position'],
    '車站 3D・單指旋轉／雙指縮放、移動、轉向': ['駅3D・1本指で回転／2本指でズーム・移動・回転', 'Station 3D · drag to rotate, two fingers to zoom, pan and turn'],
    '這個位子有人坐了': ['この席はふさがっています', 'This seat is taken'],
    '站在門口關不了門，往裡面或外面走一步': ['入口に立っているとドアを閉められません。一歩動いてください', "You're in the doorway. Step in or out to close it"],
    '多目的室平常是鎖著的，車掌幫你開鎖了': ['多目的室はふだん施錠されています。車掌が開けてくれました', 'The multipurpose room is normally locked. The conductor unlocked it for you'],
    '拉開簾子': ['カーテンを開ける', 'Open curtain'], '拉上簾子': ['カーテンを閉める', 'Close curtain'], '關門': ['ドアを閉める', 'Close door'],
    '請車掌開門': ['車掌に開けてもらう', 'Ask the conductor to open'], '開門': ['ドアを開ける', 'Open door'],
    // 下車、月台（platform.js）
    '上車': ['乗る', 'Board'], '下車': ['降りる', 'Get off'], '月台': ['ホーム', 'Platform'], '月台上': ['ホームの上', 'On foot'], '走路': ['歩く', 'On foot'], '等下一班': ['次の列車を待つ', 'Next train'], '換月台': ['別のホームへ', 'Other platform'],
    '你開的車在等你': ['運転していた列車が待っています', 'Your train is waiting for you'], '今天沒有下一班車了': ['本日の列車は終わりました', 'No more trains today'],
    '車門開了，走出去就是月台': ['ドアが開きました。外はホームです', 'The doors are open. Step out onto the platform'], '車門開了，起身走到門口就能下車': ['ドアが開きました。立ってドアまで歩くと降りられます', 'The doors are open. Stand up and walk to the door to get off'],
    '搖桿走動，推到底是快走・拖曳轉頭・車門開著就能走進去，或按「上車」': ['スティックで移動、端まで倒すと早歩き・ドラッグで見回す・開いているドアから乗れます。「乗る」でも乗れます', 'Stick to walk, push it to the edge to hurry · drag to look around · walk in through any open door, or press Board'],
    'WASD／方向鍵走動・Shift 快走・X 蹲下・滑鼠轉頭・車門開著就能走進去，或按空白鍵上車': ['WASD／矢印キーで移動・Shift で早歩き・X でしゃがむ・マウスで見回す・開いているドアから乗れます。スペースキーでも乗れます', 'WASD or arrow keys to walk · Shift to hurry · X to crouch · mouse to look · walk in through any open door, or press Space to board'],
    '搖桿走動，推到底是快走・拖曳轉頭・雙指放大縮小・點座位坐下・點餐盤、窗簾、垃圾桶會動・按門邊的按鈕開關門・右上 ⋯ 設定可改方向與速度': ['スティックで移動、端まで倒すと早歩き・ドラッグで見回す・2本指で拡大縮小・座席をタップで着席・テーブル、ブラインド、ごみ箱もタップで動く・ドア横のボタンで開閉・右上 ⋯ の設定で向きと速さを変更', 'Stick to walk, push it to the edge to hurry · drag to look · pinch to zoom · tap a seat to sit · tables, blinds and bins move too · press the buttons beside a door to open/close · ⋯ at the top right, then settings, for direction and speed'],
    '蹲下': ['しゃがむ', 'Crouch'], '站起來': ['立ち上がる', 'Get up'], '快走': ['早歩き', 'Hurry'], '還原': ['戻す', 'Reset'], '回到正常大小': ['元の大きさに戻す', 'Back to normal size'],
    'WASD／方向鍵走動・Shift 快走・X 蹲下・滑鼠轉頭・點座位坐下・點餐盤、窗簾、垃圾桶會動・F 開關門・L 上鎖・空白鍵 坐下／起身／開門・右上 ⋯ 設定可改方向與速度': ['WASD／矢印キーで移動・Shift で早歩き・X でしゃがむ・マウスで見回す・座席をクリックで着席・テーブル、ブラインド、ごみ箱も動く・F でドア開閉・L で鍵・スペースで 座る／立つ／ドア・右上 ⋯ の設定で向きと速さを変更', 'WASD / arrow keys to walk · Shift to hurry · X to crouch · mouse to look · click a seat to sit · tables, blinds and bins move too · F opens doors · L locks · Space to sit / stand / open · ⋯ at the top right, then settings, for direction and speed'],
    // 電腦：滑鼠直接轉視角
    '點一下畫面，滑鼠移動就會轉視角': ['画面をクリックすると、マウスを動かすだけで視点が回ります', 'Click the picture, then just move the mouse to look around'],
    '滑鼠轉視角・滾輪放大縮小，Z 還原・右鍵或 Esc 叫回游標・V 換視角': ['マウスで視点を回す・ホイールで拡大縮小、Z で戻す・右クリックか Esc でカーソルを戻す・V で視点切替', 'Mouse to look · wheel to zoom, Z resets · right-click or Esc brings the cursor back · V changes view'],
    '滑鼠轉頭・滾輪放大縮小，Z 還原・左鍵按中間白點對準的東西・右鍵或 Esc 叫回游標・V 換視角': ['マウスで見回す・ホイールで拡大縮小、Z で戻す・左クリックで中央の白い点が指すものを操作・右クリックか Esc でカーソルを戻す・V で視点切替', 'Mouse to look · wheel to zoom, Z resets · left-click works whatever is under the white dot · right-click or Esc brings the cursor back · V changes view'],
    '滑鼠轉頭・滾輪放大縮小，Z 還原・白點對準桿子按住左鍵就能拉・右鍵或 Esc 叫回游標・V 換視角': ['マウスで見回す・ホイールで拡大縮小、Z で戻す・白い点をハンドルに合わせ、左ボタンを押したまま動かして操作・右クリックか Esc でカーソルを戻す・V で視点切替', 'Mouse to look · wheel to zoom, Z resets · put the white dot on a handle and hold the left button to move it · right-click or Esc brings the cursor back · V changes view'],
    '右鍵 叫回游標・V 換視角': ['右クリック カーソルを戻す・V 視点切替', 'Right-click: cursor · V: change view'],
    '這個瀏覽器不能鎖定滑鼠，按住左鍵拖曳來轉視角': ['このブラウザはマウスを固定できません。左ボタンを押したままドラッグして視点を回します', "This browser can't capture the mouse. Hold the left button and drag to look around"],
    // 車上能動的東西：餐盤、椅背、窗簾、垃圾桶
    '暗': ['暗い', 'dim'], '一般': ['標準', 'normal'], '亮': ['明るい', 'bright'], '空調': ['空調', 'Air con'], '前燈': ['前灯', 'Headlights'], '尾燈': ['尾灯', 'Tail lights'], '駕駛室燈': ['運転室灯', 'Cab light'], '無線電': ['無線', 'Radio'], '廣播': ['放送', 'Announcements'], '控制電源': ['制御電源', 'Control power'], '輔助電源': ['補助電源', 'Auxiliary power'], '車門': ['ドア', 'Doors'], '保護': ['保護', 'Protection'], '車窗除霧': ['窓の曇り止め', 'Window demister'], '指示燈': ['表示灯', 'Indicator lamps'], '備用': ['予備', 'Spare'], '拿起列車電話': ['列車電話を取りました', 'Train phone picked up'], '掛回列車電話': ['列車電話を戻しました', 'Train phone put back'], '確認鈕：已按': ['確認ボタンを押しました', 'Acknowledge button pressed'], 
    '燈號測試：左邊的燈全部亮一下': ['ランプテスト：左の表示灯が全部点きます', 'Lamp test: every lamp on the left lights up'], '控制電源關著，燈號測試沒反應': ['制御電源が切のため、ランプテストは動きません', 'Control power is off: no lamp test'], '車內廣播鈴聲': ['車内放送のチャイム', 'Announcement chime'], '廣播關著，沒有聲音': ['放送が切のため、音が出ません', 'The announcement system is off: no sound'],
    '空調：開，開始送風': ['空調：入、送風が始まりました', 'Air con: on, the fan starts'], '空調：關，送風停了，室溫會慢慢變': ['空調：切、送風が止まり、室温が少しずつ変わります', 'Air con: off, the fan stops and the temperature drifts'], '前燈：關（隧道裡和晚上看得出來）': ['前灯：切（トンネルと夜に分かります）', 'Headlights: off (seen in tunnels and at night)'], '尾燈：關（隧道裡和晚上從車尾看得出來）': ['尾灯：切（トンネルと夜、後ろの運転室から分かります）', 'Tail lights: off (seen from the rear cab in tunnels and at night)'], 'ATC1：關，改由 ATC2 接手': ['ATC1：切、ATC2に切り替わりました', 'ATC1: off, ATC2 takes over'], 'ATC2：關，改由 ATC1 接手': ['ATC2：切、ATC1に切り替わりました', 'ATC2: off, ATC1 takes over'], 'ATC 兩組都關了，不顯示限速，也不會自動煞車': ['ATCは両方とも切、制限速度の表示も自動ブレーキもありません', 'Both ATC sets are off: no speed limit shown, no automatic brake'], 'ATC 兩組都關了，不顯示限速': ['ATCは両方とも切、制限速度の表示が消えました', 'Both ATC sets are off: no speed limit shown'], '無線電：關，螢幕和按鍵都沒電了': ['無線：切、画面もボタンも消えました', 'Radio: off, its screen and keys are dead'], '控制電源：關，螢幕都暗了': ['制御電源：切、画面が消えました', 'Control power: off, the screens go dark'], '控制電源：關，螢幕都暗了，也不能加速': ['制御電源：切、画面が消え、加速もできません', 'Control power: off, dark screens and no traction'], '輔助電源：關，空調、燈、雨刷、除霧都停了': ['補助電源：切、空調・室内灯・ワイパー・曇り止めが止まりました', 'Auxiliary power: off, air con, light, wipers and demister stop'], '關門電路：接通': ['戸閉回路：入', 'Door circuit: on'], '關門電路：切斷，關門燈熄了': ['戸閉回路：切、戸閉灯が消えました', 'Door circuit: off, the doors-closed lamp goes out'], '關門電路：切斷，門不會關，也不能發車': ['戸閉回路：切、ドアが閉まらず発車できません', 'Door circuit: off, the doors stay open and you can’t depart'], '保護：開，警報解除': ['保護：入、警報が止まりました', 'Protection: on, alarm cleared'], '保護：關，警報燈在閃': ['保護：切、警報灯が点滅しています', 'Protection: off, the alarm lamps flash'], '車窗除霧：開，霧會慢慢散掉': ['曇り止め：入、少しずつ晴れます', 'Demister: on, the mist clears slowly'], '車窗除霧：關，車窗會慢慢起霧': ['曇り止め：切、窓が少しずつ曇ります', 'Demister: off, the windows mist over slowly'], '備用開關，沒有接任何設備': ['予備のスイッチです。何もつながっていません', 'A spare switch, not connected to anything'], '輔助電源關著，這個沒有電': ['補助電源が切なので、電気が来ていません', 'Auxiliary power is off, so this has no power'], '打開工具櫃': ['工具棚を開けました', 'Tool cabinet opened'], '關上工具櫃': ['工具棚を閉めました', 'Tool cabinet closed'], '打開備品櫃': ['備品棚を開けました', 'Supplies cabinet opened'], '關上備品櫃': ['備品棚を閉めました', 'Supplies cabinet closed'], '打開電池櫃': ['電池棚を開けました', 'Battery cabinet opened'], '關上電池櫃': ['電池棚を閉めました', 'Battery cabinet closed'], '打開機器櫃': ['機器棚を開けました', 'Equipment cabinet opened'], '關上機器櫃': ['機器棚を閉めました', 'Equipment cabinet closed'], '打開置物櫃': ['ロッカーを開けました', 'Locker opened'], '關上置物櫃': ['ロッカーを閉めました', 'Locker closed'], '先收起折疊椅，櫃門才打得開': ['先に折りたたみ席をしまうと開けられます', 'Fold the seat away first, then this door can open'], '指令所接通了': ['指令所とつながりました', 'Connected to the control centre'], '通話結束': ['通話を終わりました', 'Call ended'], '正在呼叫指令所': ['指令所を呼び出しています', 'Calling the control centre'], '號碼已清除': ['番号を消しました', 'Number cleared'], '先按號碼，再按 #': ['番号を押してから # を押してください', 'Press a number first, then #'], '無線電沒開，按鍵沒反應': ['無線が切なので、ボタンは反応しません', 'The radio is off, so the keys do nothing'], '拿起列車電話，正在呼叫指令所': ['列車電話を取り、指令所を呼び出しています', 'Phone picked up, calling the control centre'], '拿起列車電話，但無線電沒開，沒有聲音': ['列車電話を取りましたが、無線が切なので音がしません', 'Phone picked up, but the radio is off: no sound'], '無線電沒開，發不出去': ['無線が切なので、発報できません', 'The radio is off, so nothing can be sent'], '緊急無線電發報中（只是模擬，車照常開）': ['非常無線を発報中（シミュレーションです。列車は走り続けます）', 'Emergency radio sending (only simulated, the train carries on)'], '緊急無線電已停止': ['非常無線を止めました', 'Emergency radio stopped'], '「制御」開關關著，沒有動力，先到左邊配電盤打開': ['「制御」スイッチが切です。左の配電盤で入れると動力が戻ります', 'The “制御” switch is off: no traction. Turn it on at the left panel first'], '「戸閉」開關關著，門關不起來，先到左邊配電盤打開': ['「戸閉」スイッチが切で、ドアが閉まりません。左の配電盤で入れてください', 'The “戸閉” switch is off: the doors can’t close. Turn it on at the left panel first'], '超速（駕駛室的 ATC 開關關著，扣 5 分）': ['速度超過（運転室のATCが切、5点減点）', 'Overspeed (the cab’s ATC switches are off, −5 points)'],
    '設備': ['設備', 'Cab'], '打開行李架': ['荷物棚を開ける', 'Open the locker'], '關上行李架': ['荷物棚を閉める', 'Close the locker'], '扶手收起': ['手すりを上げる', 'Grab bar up'], '扶手放下': ['手すりを下げる', 'Grab bar down'], '打開嬰兒椅': ['ベビーチェアを開く', 'Open baby chair'], '收起嬰兒椅': ['ベビーチェアをたたむ', 'Fold baby chair'], '放下尿布台': ['おむつ交換台を出す', 'Nappy table down'], '收起尿布台': ['おむつ交換台をしまう', 'Nappy table up'], '拉出床': ['ベッドを出す', 'Make the bed'], '收起床': ['ベッドをしまう', 'Put the bed away'], '放下陪同椅': ['介助者の席を出す', 'Helper’s seat down'], '收起陪同椅': ['介助者の席をしまう', 'Helper’s seat up'], '往旁邊站一點才打得開': ['少し離れると開けられます', 'Step aside so it can open'], '拿到飲料了，喝完可以丟進瓶罐孔': ['飲み物を取りました。飲んだら缶の口へ捨てられます', 'You have a drink. The can goes in the bottle and can hole afterwards'], '手上已經有一罐了，喝完丟進瓶罐孔': ['もう1本持っています。飲んだら缶の口へ', 'You already hold a can. Put it in the bottle and can hole when it’s empty'], '飲料掉下來了，再點一下拿起來': ['飲み物が出ました。もう一度タップして取ってください', 'A drink dropped. Tap again to take it'], '開雨刷': ['ワイパーを動かす', 'Wipers on'], '關雨刷': ['ワイパーを止める', 'Wipers off'], '遮陽簾拉下一半': ['日よけを半分下ろす', 'Sunshade half down'], '遮陽簾拉到底': ['日よけを全部下ろす', 'Sunshade fully down'], '遮陽簾收起': ['日よけを上げる', 'Sunshade up'], '關駕駛室燈': ['運転室の灯りを消す', 'Cab light off'], '開駕駛室燈': ['運転室の灯りをつける', 'Cab light on'], '鳴警笛': ['警笛を鳴らす', 'Horn'], '駕駛座轉開': ['運転席を回す', 'Swing the driver’s seat aside'], '駕駛座轉回來': ['運転席を元に戻す', 'Swing the driver’s seat back'], '放下折疊椅': ['折りたたみ席を出す', 'Folding seat down'], '收起折疊椅': ['折りたたみ席をしまう', 'Folding seat up'],
    '座椅': ['座席', 'Seat'], '收合': ['閉じる', 'Close'], '放下餐盤': ['テーブルを出す', 'Table down'], '餐盤拉近': ['テーブルを手前に', 'Table closer'], '收起餐盤': ['テーブルをしまう', 'Table up'], '放下牆上餐盤': ['壁のテーブルを出す', 'Wall table down'], '收起牆上餐盤': ['壁のテーブルをしまう', 'Wall table up'], '拉出扶手餐盤': ['ひじ掛けのテーブルを出す', 'Armrest table out'], '收起扶手餐盤': ['ひじ掛けのテーブルをしまう', 'Armrest table away'], '椅背放倒': ['背もたれを倒す', 'Recline'], '椅背倒到底': ['いちばん倒す', 'Recline fully'], '椅背立起': ['背もたれを戻す', 'Seat upright'], '枕頭調高': ['枕を上げる', 'Pillow up'], '枕頭調低': ['枕を下げる', 'Pillow down'], '枕頭回中間': ['枕を真ん中に', 'Pillow to middle'], '腿靠抬起': ['レッグレストを上げる', 'Legrest up'], '腿靠抬到底': ['レッグレストをいちばん上に', 'Legrest fully up'], '腿靠放下': ['レッグレストを下げる', 'Legrest down'], '放下腳踏': ['フットレストを下げる', 'Footrest down'], '收起腳踏': ['フットレストを上げる', 'Footrest up'], '關閱讀燈': ['読書灯を消す', 'Reading light off'], '開閱讀燈': ['読書灯をつける', 'Reading light on'], '中間扶手放下': ['真ん中のひじ掛けを下げる', 'Middle armrest down'], '中間扶手收起': ['真ん中のひじ掛けを上げる', 'Middle armrest up'], '把椅子轉向': ['座席を回す', 'Turn the seats'], '椅子轉回來': ['座席を元に戻す', 'Turn the seats back'], '窗簾拉下一半': ['ブラインドを半分下ろす', 'Blind half down'], '窗簾拉到底': ['ブラインドを全部下ろす', 'Blind fully down'], '窗簾拉上去': ['ブラインドを上げる', 'Blind up'], '後面的位子有人坐，留給他用': ['後ろの席に人がいます。そのままにしておきましょう', 'Someone sits behind this seat, so leave it to them'], '旁邊有人坐，扶手先不動': ['隣に人がいるので、ひじ掛けは動かせません', 'Someone sits beside it, so the armrest stays'], '先站起來才能轉椅子': ['立ってから座席を回してください', 'Stand up first, then turn the seats'], '這排有人坐，不能轉': ['この列には人がいるので回せません', 'Someone sits in this row, so it can’t be turned'], '垃圾丟進去了': ['ごみを捨てました', 'Rubbish is in the bin'], '瓶罐丟進去了': ['びん・缶を捨てました', 'Bottle or can is in the bin'],
    // 廁所：上鎖、沖水、免治、非常按鈕
    '開鎖開門': ['鍵を開けて出る', 'Unlock and open'], '使用中': ['使用中', 'Occupied'], '上鎖': ['鍵をかける', 'Lock'], '開鎖': ['鍵を開ける', 'Unlock'],
    '洗手': ['手を洗う', 'Wash hands'], '沖水': ['流す', 'Flush'], '非常按鈕': ['非常ボタン', 'Emergency call'], 'おしり': ['おしり', 'Rear wash'], 'ビデ': ['ビデ', 'Bidet'], '止': ['止', 'Stop'],
    '請按門邊的「開」按鈕開門': ['ドア横の「開」ボタンを押してください', 'Press the open button beside the door'], '請按門邊的「閉」按鈕關門': ['ドア横の「閉」ボタンを押してください', 'Press the close button beside the door'],
    '門關好了，已上鎖，門外亮「使用中」': ['ドアが閉まり、鍵がかかりました。外に「使用中」と表示されます', 'Door closed and locked. The sign outside shows "Occupied"'],
    '門自動關上了，還沒上鎖（按「閉」或「鍵」上鎖）': ['ドアが自動で閉まりました。まだ鍵はかかっていません（「閉」か「鍵」で施錠）', 'The door closed by itself and is not locked yet (press close or lock)'],
    '感應到門口有人，門重新打開': ['入口に人がいるため、ドアが再び開きます', 'Someone is in the doorway, so the door opens again'],
    '使用中（裡面有人上鎖）': ['使用中です（中から鍵がかかっています）', 'Occupied (locked from inside)'],
    '已上鎖，門外顯示「使用中」': ['鍵をかけました。外に「使用中」と表示されます', 'Locked. The sign outside shows "Occupied"'], '已開鎖': ['鍵を開けました', 'Unlocked'], '已停止': ['止めました', 'Stopped'],
    'おしり洗淨中（按「止」停止）': ['おしり洗浄中（「止」で停止）', 'Rear wash on (press Stop to stop)'], 'ビデ洗淨中（按「止」停止）': ['ビデ洗浄中（「止」で停止）', 'Bidet on (press Stop to stop)'],
    '已按下非常通報按鈕，正在呼叫乘務員': ['非常通報ボタンを押しました。乗務員を呼び出しています', 'Emergency button pressed. Calling the crew'],
    '乘務員：「どうされましたか？」（非常通話中，再按一次按鈕結束）': ['乗務員：「どうされましたか？」（非常通話中。もう一度押すと終了）', 'Crew: "What\'s the matter?" (emergency call, press the button again to end)'],
    '非常通報已取消': ['非常通報を取り消しました', 'Emergency call cancelled'], '非常通話已結束': ['非常通話を終了しました', 'Emergency call ended'],
    // 碰撞、出軌
    '列車出軌': ['列車が脱線', 'Derailment'], '列車相撞': ['列車衝突', 'Collision'],
    '滑鼠旋轉／滾輪縮放／按住 Shift 移動': ['マウスで回転／ホイールで拡大／Shift を押しながら移動', 'Mouse turns, wheel zooms, hold Shift to move'], '車站 3D': ['駅 3D', 'Station in 3D'], '單指旋轉／雙指縮放、移動、轉向': ['1本指で回転／2本指で拡大・移動・向き', 'One finger turns, two fingers zoom, move and rotate'],
    '時間、天氣、音效和設定': ['時間・天気・音・設定', 'Time, weather, sound and settings'], '資料來源': ['データ出典', 'Data sources'],
    '© OpenStreetMap・國土地理院・PLATEAU ⓘ': ['© OpenStreetMap・国土地理院・PLATEAU ⓘ', '© OpenStreetMap · GSI Japan · PLATEAU ⓘ'],
    '叫暴走列車來撞': ['暴走列車を呼んで衝突させる', 'Send a runaway train'], '叫一班暴走列車來撞': ['暴走列車を呼ぶ', 'Send a runaway train'],
    '正面對撞': ['正面衝突', 'Head-on'], '從後面追撞': ['後ろから追突', 'From behind'], '回到時刻表': ['時刻表に戻す', 'Back to timetable'],
    '前方有暴走列車衝過來了！': ['前方から暴走列車が迫っています！', 'A runaway train is coming head-on!'],
    '後面有暴走列車追上來了！': ['後ろから暴走列車が迫っています！', 'A runaway train is closing in from behind!'],
    '列車已回到時刻表': ['列車は時刻表に戻りました', 'The trains are back on the timetable'],
    '先選一班列車': ['まず列車を選んでください', 'Pick a train first'],
    '這班車已經發生碰撞': ['この列車はすでに衝突しています', 'This train has already crashed'],
    '暴走列車已經在路上了': ['暴走列車はもう向かっています', 'A runaway train is already on its way'],
    '這班車現在不在正線上': ['この列車はいま本線上にいません', "This train isn't on the main line right now"],
    '暴走列車': ['暴走列車', 'Runaway train'], '列車': ['列車', 'The train'],
    '這裡太靠近終點，沒有空間讓暴走列車開進來': ['終点に近すぎて、暴走列車が入る余地がありません', 'Too close to the terminal. There is no room for a runaway train'],
    '列車相撞了': ['列車が衝突しました', 'Trains collided'],
    '約 30 秒後回到時刻表': ['約30秒後に時刻表に戻ります', 'Back on the timetable in about 30 s'],
    // 彎道
    '彎道中': ['カーブ通過中', 'On a curve'],
    '太快了，會出軌！': ['速すぎます、脱線します！', "Too fast, you'll derail!"],
    // 駕駛模式
    'ATC 自動煞車：超過限速（扣 10 分）': ['ATCブレーキ：速度超過（−10点）', 'ATC braking: over the speed limit (−10)'],
    '緊急煞車（扣 15 分）': ['非常ブレーキ（−15点）', 'Emergency brake (−15)'],
    '車門開著，關門後才能加速': ['ドアが開いています。閉めてから加速してください', 'The doors are open. Close them before you power up'],
    '撞上車擋（扣 100 分）': ['車止めに衝突（−100点）', 'Hit the buffer stop (−100)'],
    '已到發車時間，車門已關': ['発車時刻です。ドアを閉めました', 'Departure time. Doors closed'],
    '換到另一頭': ['反対側の運転台へ', 'Go to the other cab'],
    '大曲要換方向：請按「換到另一頭」，到另一端的駕駛室': ['大曲で進行方向が変わります。「反対側の運転台へ」を押してください', 'The train reverses at Omagari: press “Go to the other cab”'],
    '已換到另一頭的駕駛室，關門後往反方向開': ['反対側の運転台に移りました。ドアを閉めたら逆方向へ発車します', 'You are in the other cab. Close the doors, then drive the other way'],
    '到發車時間了，已自動換到另一頭的駕駛室': ['発車時刻のため、反対側の運転台に自動で移りました', 'Time to leave: you were moved to the other cab'],
    '後方已沒有路線': ['後方に線路がありません', 'No track behind'],
    '駕駛中不能倒轉，已回到 1 倍速（可以快轉或暫停）': ['運転中は巻き戻せません。1倍速に戻しました（早送り・一時停止は可）', "You can't rewind while driving, so time is back to 1× (fast-forward and pause still work)"],
    '準點': ['定刻', 'On time'], '早發': ['早発', 'Early departure'], '超速': ['速度超過', 'Speeding'],
    '超速（ATC 自動煞車已在設定裡關掉，扣 5 分）': ['速度超過（設定でATCブレーキがオフ、−5点）', 'Speeding (ATC braking is off in settings, −5)'],
    '車擋': ['車止め', 'Buffer stop'], '過站': ['通過', 'Missed stop'],
    '這班車現在不在路上': ['この列車はいま走っていません', "This train isn't running right now"],
    '這班車正在回送或停放在車輛基地，等它開始載客再來開': ['この列車は回送中か車両基地に留置中です。営業運転が始まってから運転してください', "This train is running empty or parked at a depot. Try again once it's in service"],
    '這班車已經到終點了，換一班還在路上的車吧': ['この列車は終点に着いています。走行中の列車を選んでください', 'This train has reached its terminal. Pick one that is still running'],
    '操作：左手的制動桿往外轉是煞車、轉回「運轉」放開；右手的主控桿往自己拉是加速，一格一格拉。鍵盤 ↑↓ 推拉，空白鍵緊急煞車，Enter 關門，R 前進／後退。停在月台中央的停止位置，誤差越小分數越高！':
      ['操作：左手のブレーキハンドルを奥へ回すと制動、「運転」へ戻すと緩解。右手の主幹制御器は手前に引くと力行、1ノッチずつ入ります。キーボードは ↑↓、スペースで非常ブレーキ、Enter でドア閉め、R で前進／後進。ホーム中央の停止位置に近いほど高得点！',
       'Controls: the left-hand brake turns away from you to brake and back to 運転 to release; pull the right-hand master controller toward you for power, one notch at a time. Keys: up/down, Space for the emergency brake, Enter closes the doors, R forward/reverse. The closer you stop to the marker, the higher the score!'],
    '先把左手的制動桿轉回「運轉」才能加速': ['先に左手のブレーキハンドルを「運転」に戻してください', 'Turn the left-hand brake back to 運転 first, then take power'],
    '離開座位': ['席を立つ', 'Leave the seat'], '回駕駛座': ['運転席に戻る', 'Back to the cab'], '坐上駕駛座': ['運転席に座る', "Sit in the driver's seat"],
    '自動煞車': ['自動ブレーキ', 'auto brake'], '操作桿': ['マスコン', 'Control lever'],
    '操作桿往加速': ['マスコンを力行側へ', 'Lever toward power'], '操作桿往煞車': ['マスコンをブレーキ側へ', 'Lever toward brake'],
    '緊急煞車': ['非常ブレーキ', 'Emergency brake'], '緊急': ['非常', 'EB'], '切換前進後退': ['前進・後進の切り替え', 'Switch forward/reverse'],
    '前進': ['前進', 'Fwd'], '後退': ['後進', 'Rev'], '停止位置': ['停止位置', 'Stop marker'], '停止': ['停止', 'Stop'],
    '關門發車': ['ドアを閉めて発車', 'Close doors & depart'], '關門中…': ['ドア閉め中…', 'Closing doors…'], '駕駛成績': ['運転成績', 'Driving results'],
    '要先完全停下來才能切換前進／後退': ['完全に停車してから前進・後進を切り替えてください', 'Stop completely before switching direction'],
    '可以發車': ['発車できます', 'Ready to depart'], '剛好': ['ぴったり', 'Spot on'],
    '過站不停': ['通過（停車せず）', 'Missed stop'], '評等': ['評価', 'Rank'], '車站': ['駅', 'Station'], '停車誤差': ['停止誤差', 'Stop error'],
    '時間': ['時間', 'Time'], '分數': ['得点', 'Points'], '留在這裡': ['このまま続ける', 'Stay here'],
    // 調度員模式
    '新幹線總合指令所': ['新幹線総合指令所', 'Shinkansen General Control Center'], '第 2 總合指令所': ['第2総合指令所', '2nd General Control Center'],
    '博多總合指令所': ['博多総合指令所', 'Hakata General Control Center'], '新幹線指令': ['新幹線指令', 'Shinkansen Control (JR East)'],
    '北陸新幹線指令': ['北陸新幹線指令', 'Hokuriku Shinkansen Control'], '札幌總合指令所': ['札幌総合指令所', 'Sapporo General Control Center'],
    'JR東海': ['JR東海', 'JR Central'], 'JR西日本': ['JR西日本', 'JR West'], 'JR九州': ['JR九州', 'JR Kyushu'], 'JR東日本': ['JR東日本', 'JR East'], 'JR北海道': ['JR北海道', 'JR Hokkaido'],
    '備援': ['バックアップ', 'Backup'], '大阪（新大阪附近）': ['大阪（新大阪付近）', 'Osaka (near Shin-Osaka)'], '福岡（博多）': ['福岡（博多）', 'Fukuoka (Hakata)'],
    '金澤（推定）': ['金沢（推定）', 'Kanazawa (estimated)'], '札幌': ['札幌', 'Sapporo'],
    '負責東海道、山陽新幹線。JR東海和JR西日本的指令員在同一個房間，以新大阪為界分工；JR九州也派人常駐協調。確切地址不公開。':
      ['東海道・山陽新幹線を担当。JR東海とJR西日本の指令員が同じ部屋で、新大阪を境に分担しています。JR九州の担当者も常駐して調整。正確な所在地は非公開。', 'Runs the Tokaido and Sanyo Shinkansen. JR Central and JR West dispatchers share one room and split the work at Shin-Osaka; JR Kyushu also keeps staff there. The exact address is not public.'],
    '東京指令所萬一不能用時的備援，設備跟東京一樣、平常開著待命，每年 12 月會切換過來演練一次。':
      ['東京の指令所が使えないときのバックアップ。設備は東京と同じで常に待機しており、毎年12月に切り替え訓練を行います。', 'Backup for when the Tokyo center is unavailable. Same equipment as Tokyo, always on standby, with a switch-over drill every December.'],
    '九州新幹線（博多～鹿兒島中央）和西九州新幹線（武雄溫泉～長崎）。': ['九州新幹線（博多～鹿児島中央）と西九州新幹線（武雄温泉～長崎）。', 'Kyushu Shinkansen (Hakata–Kagoshima-Chuo) and Nishi-Kyushu Shinkansen (Takeo-Onsen–Nagasaki).'],
    '東北、上越、山形、秋田新幹線，以及北陸新幹線東京～上越妙高。確切地址不公開。': ['東北・上越・山形・秋田新幹線と、北陸新幹線の東京～上越妙高。正確な所在地は非公開。', 'Tohoku, Joetsu, Yamagata and Akita Shinkansen, plus the Hokuriku Shinkansen from Tokyo to Joetsumyoko. The exact address is not public.'],
    '北陸新幹線上越妙高～敦賀由JR西日本管理，但指令所設在哪裡沒有找到公開資料，這裡先放在金澤。': ['北陸新幹線の上越妙高～敦賀はJR西日本の管理ですが、指令所の場所は公開資料が見つからないため、ここでは金沢に置いています。', 'JR West runs the Hokuriku Shinkansen from Joetsumyoko to Tsuruga, but no public source says where its control center is, so it is placed in Kanazawa here.'],
    '北海道新幹線（新青森～新函館北斗）。運行管理系統 CYGNUS 的中央裝置就裝在這裡。': ['北海道新幹線（新青森～新函館北斗）。運行管理システム CYGNUS の中央装置がここにあります。', 'Hokkaido Shinkansen (Shin-Aomori–Shin-Hakodate-Hokuto). The central unit of the CYGNUS traffic control system is here.'],
    '調度員模式需要駕駛模式的控制器': ['指令員モードには運転モードの制御が必要です', 'Dispatcher mode needs the driving-mode controller'],
    '請重新整理頁面': ['ページを再読み込みしてください', 'Please reload the page'],
    '這班車剛出軌': ['この列車は脱線したばかりです', 'This train just derailed'], '這班車剛發生碰撞': ['この列車は衝突したばかりです', 'This train just crashed'],
    '現場清除後才能接管': ['現場の片付けが終わるまで操作できません', 'You can take over once the scene is cleared'],
    '這班車現在不能接管': ['この列車はいま操作できません', "This train can't be taken over right now"],
    '調度中時間改成 1 倍速': ['指令中は1倍速にしました', 'Time set to 1× while dispatching'], '列車照真實時間開': ['列車は実時間で走ります', 'Trains run in real time'],
    '調度員': ['指令員', 'the dispatcher'],
    '正在月台停車，發車時間到會照目標速度出發': ['ホームに停車中。発車時刻になると目標速度で出発します', "Stopped at the platform. It leaves at the target speed when it's time"],
    '已離開時刻表運行': ['時刻表を離れて運転中', 'Now running off the timetable'],
    '列車回到時刻表上的位置': ['列車は時刻表どおりの位置に戻ります', 'The train returns to its timetable position'],
    '調度員模式': ['指令員モード', 'Dispatcher mode'], '收起': ['折りたたむ', 'Collapse'], '關閉調度員模式': ['指令員モードを閉じる', 'Close dispatcher mode'],
    '選一個指令所，就能遠端操縱它管轄的列車': ['指令所を選ぶと、その管轄の列車を遠隔操作できます', 'Pick a control center to remote-control the trains it manages'],
    '現在不在路上': ['いまは走っていません', 'Not running right now'], '接管這班車': ['この列車を操作する', 'Take over this train'],
    '在彎道出軌，等待現場清除': ['カーブで脱線、片付け待ち', 'Derailed on a curve, waiting for clean-up'],
    '發生碰撞，等待現場清除': ['衝突、片付け待ち', 'Crashed, waiting for clean-up'],
    '倒車中': ['後退中', 'Reversing'], '前方沒有停靠站': ['この先に停車駅はありません', 'No more stops ahead'],
    '停車中': ['停車中', 'Stopping'], '待命（按出發）': ['待機（「出発」で発車）', 'Standing by (press Go)'], 'ATC 自動煞車': ['ATCブレーキ', 'ATC braking'],
    'km/h （倒車，最快 15）': ['km/h （後退、最高15）', 'km/h (reverse, max 15)'],
    '目標': ['目標', 'Target'], '目標時速': ['目標速度', 'Target speed'],
    '出發': ['出発', 'Go'], '停車': ['停車', 'Stop'], '倒車': ['後退', 'Reverse'], '跟著看': ['追跡', 'Watch'],
    '交還時刻表（瞬間回到原本位置）': ['時刻表に戻す（元の位置へ瞬時に戻ります）', 'Hand back to timetable (jumps back to its place)'],
    '選一個指令所當你的辦公室。位置照現實中各家JR的指令所（確切地址都不公開，地圖上標在所在城市）。':
      ['あなたの職場にする指令所を選んでください。位置は実在するJR各社の指令所に合わせています（正確な所在地は非公開のため、地図では所在都市に表示）。', 'Pick a control center as your office. They match the real JR control centers (exact addresses are not public, so the map shows the city).'],
    '全部交還時刻表': ['すべて時刻表に戻す', 'Hand all back to timetable'], '全部交還': ['すべて戻す', 'Hand all back'],
    '指令所': ['指令所', 'Centers'], '地圖': ['地図', 'Map'],
    '點清單或地圖上的列車': ['リストか地図の列車をタップ', 'Tap a train in the list or on the map'],
    '，再按「接管」就能遠端操縱。': ['し、「操作する」を押すと遠隔操作できます。', ', then press "Take over" to control it remotely.'],
    '管轄中的列車': ['管轄内の列車', 'Trains in this area:'], '班（點一下選取）': ['本（タップで選択）', '(tap to select)'],
    '所有列車回到時刻表上的位置': ['すべての列車が時刻表どおりの位置に戻ります', 'All trains return to their timetable positions'],
    '目標速度超過路線最高速': ['目標速度が路線の最高速度を超えています', "The target is above the line's top speed"],
    'ATC 開著時會自動限速': ['ATCがオンのときは自動で制限されます', 'ATC limits the speed while it is on'],
    '現在沒有停在月台': ['いまはホームに停車していません', 'Not stopped at a platform'], '停靠時才能提早關門': ['停車中のみドアを早く閉められます', 'You can close the doors early only while stopped'],
    '車門關閉，準備發車': ['ドアを閉めました。発車します', 'Doors closed, ready to depart'],
    '要先停車才能換方向': ['停車してから方向を切り替えてください', 'Stop before changing direction'], '停靠中不能倒車': ['停車中は後退できません', "Can't reverse while at a stop"],
    '先關門發車': ['先にドアを閉めて発車してください', 'Close the doors and depart first'],
    '切換成倒車（最快 15 km/h）': ['後退に切り替え（最高 15 km/h）', 'Reverse (max 15 km/h)'], '切換回前進': ['前進に戻しました', 'Back to forward'],
    '按「出發」開始倒車': ['「出発」で後退を開始', 'Press Go to start reversing'],
    '即將相撞': ['衝突直前', 'Collision imminent'], '列車接近警告': ['列車接近警報', 'Trains too close'],
    '先不理（30 秒）': ['無視（30秒）', 'Ignore (30 s)'], '被接管的列車開始緊急煞車': ['操作中の列車が非常ブレーキをかけました', 'Controlled trains are emergency braking'],
    '現場清除後可以再操縱，或交還時刻表。': ['片付けが終われば再び操作するか、時刻表に戻せます。', 'Once cleared you can control it again or hand it back to the timetable.'],
    '兩班車都停下來了。現場清除後可以再操縱，或交還時刻表。': ['2本とも停止しました。片付けが終われば再び操作するか、時刻表に戻せます。', 'Both trains have stopped. Once cleared you can control them again or hand them back to the timetable.'],
    '指': ['指', 'C'],
    // 設定選單
    '操作方向': ['操作の向き', 'Controls'], '上下反轉': ['上下反転', 'Invert up/down'], '看上看下的方向相反，手指和滑鼠都適用': ['上下を見る向きを逆にします（指でもマウスでも）', 'Reverse looking up and down, for fingers and mouse alike'],
    '左右反轉': ['左右反転', 'Invert left/right'], '轉左轉右的方向相反，手指和滑鼠都適用': ['左右を向く向きを逆にします（指でもマウスでも）', 'Reverse looking left and right, for fingers and mouse alike'],
    '視角與走路': ['視点と歩行', 'View and walking'], '視角靈敏度': ['視点の感度', 'Look sensitivity'], '手指拖動或滑鼠移動時畫面轉多快': ['指やマウスを動かしたときの回転の速さ', 'How fast the view turns as you drag or move the mouse'],
    '走路速度': ['歩く速さ', 'Walking speed'], '車廂、月台和車站裡走動的速度': ['車内・ホーム・駅を歩く速さ', 'How fast you walk in trains, on platforms and in stations'],
    '駕駛室視野': ['運転台の視野', 'Cab view'], '數字越大越靠近車窗；在駕駛室也能用雙指或滑鼠滾輪縮放': ['大きいほど前面窓に近づきます。運転台では2本指やマウスホイールでも拡大・縮小できます', 'Higher puts you closer to the windscreen; in the cab you can also pinch or use the mouse wheel to zoom'],
    '已按下非常按鈕，站務員正在過來': ['非常ボタンを押しました。係員が向かっています', 'Emergency button pressed. A member of staff is on her way'], '已取消，站務員不過來了': ['取り消しました。係員は戻ります', 'Cancelled. The staff member is going back'], '站務員已經在門外了': ['係員はもうドアの外にいます', 'The staff member is already outside the door'],
    '站務員敲門：「請問您還好嗎？」': ['係員がノック：「お客様、大丈夫ですか？」', 'Staff, knocking: "Are you all right?"'], '站務員又敲了敲門：「您聽得到嗎？還好嗎？」': ['係員がもう一度ノック：「聞こえますか？大丈夫ですか？」', 'Staff, knocking again: "Can you hear me? Are you all right?"'], '站務員：「剛才是您按的嗎？還好嗎？」': ['係員：「ボタンを押されましたか？大丈夫ですか？」', 'Staff: "Did you press the button? Are you all right?"'],
    '站務員：「不好意思，我開門確認一下。」': ['係員：「失礼します。ドアを開けて確認します。」', 'Staff: "Excuse me, I am opening the door to check."'], '站務員：「門開了，請慢慢來。還好嗎？」': ['係員：「ドアが開きました。ゆっくりどうぞ。大丈夫ですか？」', 'Staff: "The door is open, take your time. Are you all right?"'], '站務員：「好的，有需要請再按按鈕。」': ['係員：「わかりました。ご用の際はまたボタンを押してください。」', 'Staff: "All right. Press the button again if you need anything."'], '站務員看了看，裡面沒有人，按鈕已復位': ['係員が確認しましたが中に誰もいません。ボタンを戻しました', 'The staff member looked in, found nobody and reset the button'],
    '我沒事，謝謝': ['大丈夫です、ありがとう', "I'm fine, thanks"], '請幫我開門': ['ドアを開けてください', 'Please open the door'], '站務員': ['係員', 'Staff'],
    '自己的樣子': ['自分の姿', 'Your body'], '在車裡看得到自己': ['車内で自分が見える', 'See yourself in the train'], '低頭和照鏡子時看得到，坐下、走路、駕駛都會跟著動': ['下を向いたときや鏡に映ります。座る、歩く、運転する動きにも合わせます', 'Seen when you look down and in mirrors; it sits, walks and drives with you'], '男生': ['男性', 'Man'], '女生': ['女性', 'Woman'], '不顯示': ['表示しない', 'Hidden'],
    '站到小便斗前': ['小便器の前に立つ', 'Stand at the urinal'], '離開小便斗': ['小便器から離れる', 'Step away'],
    '畫面': ['画面', 'Picture'], '3D 畫質': ['3D画質', '3D quality'], '自動：畫面變慢時先降低遠景的清晰度，順了再調回來': ['自動：動きが重くなると遠景の鮮明さを下げ、軽くなると戻します', 'Auto: lowers the sharpness of the scenery when the picture slows down, and brings it back when it runs smoothly'],
    '自動': ['自動', 'Auto'], '高': ['高', 'High'], '中': ['中', 'Medium'], '低': ['低', 'Low'], '顯示 fps': ['fpsを表示', 'Show fps'], '掉格紀錄': ['カクつきの記録', 'Slow-frame record'], '開著 fps 顯示時，變慢的時刻會記在這支手機裡，不會傳出去': ['fps表示中、動きが重くなった時刻をこの端末だけに記録します。外部には送信しません', 'While fps is shown, slow moments are noted on this device only and never sent anywhere'], '複製': ['コピー', 'Copy'], '已複製': ['コピーしました', 'Copied'], '複製失敗': ['コピーできませんでした', 'Could not copy'], '在上方用一小行顯示每秒畫了幾格': ['1秒間に描いたコマ数を上のほうに1行で表示します', 'Shows how many frames are drawn each second, in one small line at the top'],
    '最慢一格': ['最も遅いコマ', 'Slowest frame'], '畫質': ['画質', 'Quality'],
    '聲音': ['サウンド', 'Sound'], '3D 音效': ['3D効果音', '3D sound'], '跟車時的行駛聲、車門鈴聲': ['追跡中の走行音やドアチャイム', 'Running noise and door chimes while following'],
    '音效音量': ['効果音の音量', 'Effects volume'], '鋼琴配樂音量': ['ピアノBGMの音量', 'Piano music volume'],
    '駕駛模式': ['運転モード', 'Driving mode'],
    '超速時自動幫你煞車；關掉就要自己小心，可能會過站或撞車擋': ['速度超過で自動的にブレーキをかけます。オフにすると駅を通過したり車止めに衝突したりすることがあります', 'Brakes for you when you go over the limit. With it off, watch out for missed stops and buffer stops'],
    '操作桿放左邊': ['マスコンを左側に', 'Lever on the left'], '加速煞車的操作桿改放在畫面左邊': ['マスコンを画面の左側に表示します', 'Put the power/brake lever on the left of the screen'],
    '恢復預設': ['初期設定に戻す', 'Reset'], '完成': ['完了', 'Done'],
    '設定只存在這個瀏覽器，換手機或電腦要再設一次。': ['設定はこのブラウザだけに保存されます。別のスマホやパソコンでは設定し直してください。', 'Settings are saved in this browser only. Set them again on another phone or computer.'],
    '角色出處': ['キャラクターについて', 'Characters'],
    '車上偶爾會遇到東北ずん子、ずんだもん和初音ミク。這是個人做的非營利網站，不是官方作品。': ['車内でまれに東北ずん子、ずんだもん、初音ミクに会えます。個人が作った非営利のサイトで、公式の作品ではありません。', 'Now and then you may meet Tohoku Zunko, Zundamon or Hatsune Miku on board. This is a personal, non-commercial site, not an official work.'],
    '東北ずん子、ずんだもん：依照東北ずん子・ずんだもんプロジェクト的使用規範繪製': ['東北ずん子、ずんだもん：東北ずん子・ずんだもんプロジェクトのガイドラインに沿って描いたものです。', 'Tohoku Zunko and Zundamon: drawn under the guidelines of the Tohoku Zunko / Zundamon Project.'],
    '初音ミク：這個作品依照 Piapro Character License，描繪 Crypton Future Media, INC. 的角色「初音ミク」': ['この作品はピアプロ・キャラクター・ライセンスに基づいてクリプトン・フューチャー・メディア株式会社のキャラクター「初音ミク」を描いたものです。', 'This work depicts Hatsune Miku, a character of Crypton Future Media, INC., under the Piapro Character License.'],
  };

  // 句型：{0} {1} 是會變的部分，翻好之後放回去。比較長的句型先試。
  const P = [
    ['{0}：開', '{0}：入', '{0}: on'], ['{0}：關', '{0}：切', '{0}: off'],
    ['無線電切到 CH {0}', '無線を CH {0} に切り替えました', 'Radio switched to CH {0}'], ['撥號：{0}', '番号：{0}', 'Dialling: {0}'], ['儀表亮度：{0}', '計器の明るさ：{0}', 'Instrument brightness: {0}'], ['駕駛室燈亮度：{0}', '運転室灯の明るさ：{0}', 'Cab light: {0}'], ['空調溫度：{0}°C', '空調温度：{0}°C', 'Air con: {0}°C'],
    ['{0} {1#}號', '{0}{1}号', '{0} {1}'],
    ['{0}新幹線', '{0}新幹線', '{0} Shinkansen'],
    ['{0}系', '{0}系', '{0} Series'],
    ['{0} 站', '{0}駅', '{0} Station'],
    ['{0} → {1}', '{0} → {1}', '{0} → {1}'],
    ['{0#} 班', '{0} 本', '{0} trains'],
    ['{0#} 分', '{0}分', '{0} min'],
    ['{0#} 秒', '{0}秒', '{0} s'],
    ['{0#} 分 {1#} 秒', '{0}分{1}秒', '{0} min {1} s'],
    ['{0#} 公尺', '{0} m', '{0} m'],
    ['{0#} 公里', '{0} km', '{0} km'],
    ['{0#} 公分', '{0} cm', '{0} cm'],
    ['{0}站 留置線', '{0}駅 留置線', '{0} Station sidings'],
    ['JST・{0}', 'JST・{0}', 'JST · {0}'],
    ['JR東海：{0}', 'JR東海：{0}', 'JR Central: {0}'],
    ['東海道新幹線 {0} 班晚 5 分以上', '東海道新幹線 {0}本が5分以上遅れ', 'Tokaido Shinkansen: {0} trains 5+ min late'],
    // 列車狀態
    ['停在 {0}', '{0}に停車中', 'Stopped at {0}'],
    ['開往 {0}', '次は{0}', 'Next: {0}'],
    ['往 {0}', '{0}行き', 'to {0}'],
    ['從 {0}', '{0}から', 'from {0}'],
    ['停靠 {0}', '{0}に停車中', 'Stopped at {0}'],
    ['已入庫，停放在 {0}', '入庫済み、{0}に留置中', 'In the depot, parked at {0}'],
    ['停放在 {0}，{1} 出庫回送到 {2}', '{0}に留置中、{1}に出庫して{2}へ回送', 'Parked at {0}; leaves at {1} and runs empty to {2}'],
    ['回送中：{0} → {1}，{2} 發車', '回送中：{0} → {1}、{2}発車', 'Running empty: {0} → {1}, departs {2}'],
    ['回送中：{0} → {1}', '回送中：{0} → {1}', 'Running empty: {0} → {1}'],
    ['{0} 等待發車，{1} 開往 {2}（由 {3} {4#}號折返）', '{0}で発車待ち、{1}発 {2}行き（{3}{4}号の折り返し）', 'Waiting at {0}, leaves {1} for {2} (turning back from {3} {4})'],
    ['{0} 等待發車，{1} 開往 {2}（從 {3}回送過來）', '{0}で発車待ち、{1}発 {2}行き（{3}から回送）', 'Waiting at {0}, leaves {1} for {2} (came empty from {3})'],
    ['{0} 等待發車，{1} 開往 {2}', '{0}で発車待ち、{1}発 {2}行き', 'Waiting at {0}, leaves {1} for {2}'],
    ['已抵達終點 {0}，之後折返為 {1} {2#}號（{3}）', '終点{0}に到着、このあと{1}{2}号（{3}発）として折り返し', 'Arrived at terminal {0}; turns back as {1} {2} ({3})'],
    ['已抵達終點 {0}，之後回送到 {1}', '終点{0}に到着、このあと{1}へ回送', 'Arrived at terminal {0}; then runs empty to {1}'],
    ['已抵達終點 {0}', '終点{0}に到着', 'Arrived at terminal {0}'],
    ['停靠 {0}，下一站 {1} {2}', '{0}に停車中、次は{1} {2}着', 'Stopped at {0}, next {1} at {2}'],
    ['開往 {0}，{1} 到站', '次は{0}、{1}着', 'Next {0}, arriving {1}'],
    ['已折返為 {0} {1#}號，{2} 從 {3} 發車', '{0}{1}号として折り返し、{2}に{3}を発車', 'Turned back as {0} {1}, leaves {3} at {2}'],
    ['今天的營運已結束，停放在 {0}', '本日の運用は終了、{0}に留置中', 'Done for today, parked at {0}'],
    ['已在 {0} 結束營運', '{0}で運用終了', 'Finished service at {0}'],
    ['前一班 {0} {1#}號 {2} 抵達 {3} 後折返，{4} 發車', '前の{0}{1}号が{2}に{3}に着いて折り返し、{4}発車', 'Turns back from {0} {1} (arrives {3} at {2}), leaves {4}'],
    ['{0} 從 {1}出庫，{2} 從 {3} 發車', '{0}に{1}を出庫、{2}に{3}を発車', 'Leaves {1} at {0}, departs {3} at {2}'],
    ['{0} 從 {1} 發車', '{0}に{1}を発車', 'Departs {1} at {0}'],
    ['晚約 {0} 分', '約{0}分遅れ', '~{0} min late'],
    ['倒轉 {0} 倍', '{0}倍で巻き戻し', 'Rewind {0}×'],
    ['{0} 倍速', '{0}倍速', '{0}× speed'],
    ['倒轉 {0}', '巻き戻し {0}', 'Rewind {0}'],
    ['{0} 快轉', '{0} 早送り', '{0} fast-forward'],
    ['到 {0#}', '{0}着', 'Arr. {0}'],
    ['發 {0#}', '{0}発', 'Dep. {0}'],
    ['抵達終點 {0} 站', '終点 {0}駅に到着', 'Arrived at terminal {0}'],
    ['抵達 {0} 站', '{0}駅に到着', 'Arriving at {0}'],
    ['通過 {0} 站', '{0}駅を通過', 'Passing {0}'],
    ['下一站 {0}', '次は {0}', 'Next: {0}'],
    ['累計造訪 {0} 次', '累計訪問 {0} 回', '{0} visits in total'],
    ['3D 載入 {0} 秒', '3D読み込み {0} 秒', '3D loaded in {0} s'],
    // 天氣
    ['{0} {1}°C・降水 {2} mm', '{0} {1}°C・降水 {2} mm', '{0} {1}°C · {2} mm precipitation'],
    ['{0} {1}°C', '{0} {1}°C', '{0} {1}°C'],
    ['平年積雪約 {0} cm', '平年の積雪 約{0} cm', 'usual snow depth ~{0} cm'],
    ['附近觀測積雪約 {0} cm', '付近の観測積雪 約{0} cm', 'snow measured nearby ~{0} cm'],
    ['日期 {0}', '日付 {0}', 'Date {0}'],
    ['{0} 的紀錄：{1}（非即時）', '{0}の記録：{1}（ライブではありません）', 'Record of {0}: {1} (not live)'],
    ['{0} 的紀錄：{1}', '{0}の記録：{1}', 'Record of {0}: {1}'],
    ['平年氣溫 {0}°C（非即時）', '平年の気温 {0}°C（ライブではありません）', 'Usual temperature {0}°C (not live)'],
    ['平年氣溫 {0}°C', '平年の気温 {0}°C', 'Usual temperature {0}°C'],
    ['雪景天氣：{0}', '雪景色の天気：{0}', 'Snow view weather: {0}'],
    ['天氣（手動選擇）：{0}', '天気（手動）：{0}', 'Weather (manual): {0}'],
    ['列車所在地天氣：{0}', '列車の現在地の天気：{0}', 'Weather at the train: {0}'],
    ['即時：{0}', 'ライブ：{0}', 'Live: {0}'],
    ['{0}（手動）', '{0}（手動）', '{0} (manual)'],
    // 3D 畫面
    ['附近列車 {0} 班', '付近の列車 {0} 本', '{0} trains nearby'],
    ['下一班 {0} {1#}號 {2}', '次は {0}{1}号 {2}発', 'Next: {0} {1}, {2}'],
    ['{0} {1#}號 停車中', '{0}{1}号 停車中', '{0} {1} at the platform'],
    ['{0} {1#}號 開走了', '{0}{1}号が発車しました', '{0} {1} has left'],
    ['{0} {1#}號 快進站了', '{0}{1}号がまもなく到着します', '{0} {1} is about to arrive'],
    ['{0} {1#}號 停在另一個月台，已經帶你過去', '{0}{1}号は別のホームに着くので、そちらへ移動しました', '{0} {1} stops at another platform, so you have been taken there'],
    ['{0} km/h', '{0} km/h', '{0} km/h'],
    ['{0} 號車（共 {1} 節）', '{0}号車（全{1}両）', 'Car {0} of {1}'],
    ['視角：{0}', '視点：{0}', 'View: {0}'],
    ['{0}・{1} 節', '{0}・{1}両', '{0} · {1} cars'],
    ['時速 {0} km/h，彎道限速 {1} km/h（半徑 {2} m）', '時速 {0} km/h、カーブ制限 {1} km/h（半径 {2} m）', '{0} km/h on a curve limited to {1} km/h (radius {2} m)'],
    ['相對時速 {0} km/h', '相対速度 {0} km/h', 'Closing speed {0} km/h'],
    ['{0}快撞上了！還有 {1} 秒', '{0}と衝突しそう！あと {1} 秒', '{0}: about to collide! {1} s left'],
    ['{0}就要撞上了！還有 {1} 秒', '{0}と衝突寸前！あと {1} 秒', '{0}: impact imminent! {1} s left'],
    // 碰撞、彎道
    ['{0} 在彎道出軌了', '{0}がカーブで脱線しました', '{0} derailed on a curve'],
    ['時速 {0} km/h，彎道限速 {1} km/h。約 30 秒後回到時刻表', '時速 {0} km/h、カーブ制限 {1} km/h。約30秒後に時刻表に戻ります', '{0} km/h on a {1} km/h curve. Back on the timetable in about 30 s'],
    ['前方 {0} 彎道', 'この先 {0} でカーブ', 'Curve in {0}'],
    ['{0}　限速', '{0}　制限', '{0} · limit'],
    ['（半徑 {0} m）', '（半径 {0} m）', ' (radius {0} m)'],
    ['彎道限速 {0} km/h，這個速度會出軌', 'カーブ制限 {0} km/h、この速度では脱線します', "Curve limit {0} km/h. At this speed you'll derail"],
    ['前方彎道限速 {0} km/h', 'この先カーブ制限 {0} km/h', 'Curve ahead, limit {0} km/h'],
    ['{0} 進彎道太快會出軌', '{0} カーブ進入が速すぎて脱線のおそれ', '{0} is entering a curve too fast and may derail'],
    ['時速 {0} km/h，前方彎道限速 {1} km/h', '時速 {0} km/h、この先カーブ制限 {1} km/h', '{0} km/h, curve ahead limited to {1} km/h'],
    // 駕駛模式
    ['停過頭 {0} 公尺，可切到「後退」退回停止位置（最快 15 km/h）', '{0} m 行き過ぎ。「後進」に切り替えて停止位置まで戻れます（最高 15 km/h）', 'Overshot by {0} m. Switch to Rev to back up to the stop marker (max 15 km/h)'],
    ['離停止位置還差 {0} 公尺', '停止位置まであと {0} m', '{0} m short of the stop marker'],
    ['提早 {0} 發車（扣分）', '{0}早く発車（減点）', 'Left {0} early (penalty)'],
    ['{0} 過站未停（扣 50 分）', '{0}を通過してしまいました（−50点）', 'Missed the stop at {0} (−50)'],
    ['{0}　停車誤差 {1} 公尺', '{0}　停止誤差 {1} m', '{0}: stopped {1} m off'],
    ['{0}（{1} 分）', '{0}（{1}点）', '{0} ({1} pts)'],
    ['晚 {0}', '{0}遅れ', '{0} late'],
    ['早 {0}', '{0}早い', '{0} early'],
    ['終點 {0} 到了', '終点 {0} に到着', 'Arrived at terminal {0}'],
    ['終點', '終点', 'Arrived at'],
    ['到了', 'に到着', ''],
    ['停靠', '停車中', 'Stopped at'],
    ['下一站', '次は', 'Next:'],
    ['發車 {0}　還有 {1}', '{0}発　あと{1}', 'Departs {0}　in {1}'],
    ['發車 {0}', '{0}発', 'Departs {0}'],
    ['預定 {0} 到', '{0}着予定', 'Due {0}'], ['{0#}:{1#} 到', '{0}:{1}着', 'Due {0}:{1}'],
    ['得分 {0}（扣分 {1} 次）', 'スコア {0}（減点 {1} 回）', 'Score {0} ({1} penalties)'],
    ['得分 {0}', 'スコア {0}', 'Score {0}'],
    ['還有 {0} m', 'あと {0} m', '{0} m to go'],
    ['超過 {0} m', '{0} m 行き過ぎ', '{0} m past'],
    ['扣分：{0}', '減点：{0}', 'Penalties: {0}'],
    ['{0} {1#}號 駕駛成績', '{0}{1}号 運転成績', '{0} {1}: driving results'],
    ['總分 {0}', '総得点 {0}', 'Total {0}'],
    // 調度員模式
    ['{0} 改由{1}遠端操縱', '{0}を{1}が遠隔操作', '{0} is now remote-controlled by {1}'],
    ['{0} 交還時刻表', '{0}を時刻表に戻しました', '{0} handed back to the timetable'],
    ['{0} 停在 {1}', '{0}が{1}に停車', '{0} stopped at {1}'],
    ['停車誤差 {0} 公分', '停止誤差 {0} cm', 'Stopped {0} cm off'],
    ['停車誤差 {0} 公尺', '停止誤差 {0} m', 'Stopped {0} m off'],
    ['時速 {0} km/h，照時刻表行駛中', '時速 {0} km/h、時刻表どおり運転中', '{0} km/h, running to timetable'],
    ['停在 {0}，開門上下客中', '{0}に停車、乗降中', 'Stopped at {0}, doors open'],
    ['下一個停靠站 {0}', '次の停車駅 {0}', 'Next stop {0}'],
    ['跟 {0} 只差 {1}', '{0}まであと {1}', 'Only {1} from {0}'],
    ['{0}操縱中', '{0}が操作中', 'Controlled by {0}'],
    ['這段路線最高約 {0} km/h，ATC 會擋住超速（設定裡關掉 ATC 就能真的超速）；每個停靠站會自己停好、開關門', 'この区間の最高速度は約 {0} km/h。ATCが速度超過を防ぎます（設定でATCを切ると本当に超過できます）。各停車駅では自動で停車しドアを開閉します', 'Top speed here is about {0} km/h and ATC stops you going faster (turn ATC off in settings to really speed). It stops and works the doors at every station by itself'],
    ['這段路線最高約 {0} km/h，ATC 會擋住超速；每個停靠站會自己停好、開關門', 'この区間の最高速度は約 {0} km/h。ATCが速度超過を防ぎます。各停車駅では自動で停車しドアを開閉します', 'Top speed here is about {0} km/h and ATC stops you going faster. It stops and works the doors at every station by itself'],
    ['操縱中的列車 {0} 班', '操作中の列車 {0} 本', 'Trains under your control: {0}'],
    ['選中的 {0} 不歸這個指令所管。', '選択中の{0}はこの指令所の管轄外です。', '{0} is not managed by this center.'],
    ['切換到 {0}（{1}）', '{0}（{1}）に切り替え', 'Switch to {0} ({1})'],
    ['停在 {0}・終點 {1}', '{0}に停車・終点{1}', 'At {0} · to {1}'],
    ['往 {0}・終點 {1}', '次は{0}・終点{1}', 'Next {0} · to {1}'],
    ['・終點 {0}', '終点{0}', 'To {0}'],
    ['{0} 和 {1} 在同一條軌道上越來越近', '{0}と{1}が同じ線路上で接近しています', '{0} and {1} are closing in on the same track'],
    ['距離 {0}・照目前速度約 {1} 秒後相撞（另外還有 {2} 組列車太接近）', '距離 {0}・このままだと約{1}秒後に衝突（ほかに{2}組が接近中）', '{0} apart · collision in about {1} s at this speed ({2} more pairs too close)'],
    ['距離 {0}・照目前速度約 {1} 秒後相撞', '距離 {0}・このままだと約{1}秒後に衝突', '{0} apart · collision in about {1} s at this speed'],
    ['{0} 以時速 {1} km/h 進入彎道，彎道限速 {2} km/h（半徑 {3} 公尺），出軌停下來了。', '{0}が時速 {1} km/h でカーブに進入（制限 {2} km/h、半径 {3} m）し、脱線して停止しました。', '{0} entered a curve at {1} km/h (limit {2} km/h, radius {3} m) and derailed.'],
    ['{0} 撞上了 {1}（相對時速 {2} km/h）', '{0}が{1}に衝突（相対速度 {2} km/h）', '{0} hit {1} (closing speed {2} km/h)'],
  ];

  // 列車名（英文）
  const KANA = { 'のぞみ': 'Nozomi', 'ひかり': 'Hikari', 'こだま': 'Kodama', 'みずほ': 'Mizuho', 'さくら': 'Sakura', 'つばめ': 'Tsubame', 'かもめ': 'Kamome', 'はやぶさ': 'Hayabusa', 'はやて': 'Hayate',
    'こまち': 'Komachi', 'やまびこ': 'Yamabiko', 'なすの': 'Nasuno', 'つばさ': 'Tsubasa', 'とき': 'Toki', 'たにがわ': 'Tanigawa', 'かがやき': 'Kagayaki', 'はくたか': 'Hakutaka', 'あさま': 'Asama', 'つるぎ': 'Tsurugi' };

  // 站名：{ 中文: [日文, 英文] }（從 stnames.json 產生，英文去掉長音符號）
  const ST = {"東京":["東京","Tokyo"],
    "品川":["品川","Shinagawa"],
    "新橫濱":["新横浜","Shin-Yokohama"],
    "小田原":["小田原","Odawara"],
    "熱海":["熱海","Atami"],
    "三島":["三島","Mishima"],
    "新富士":["新富士","Shin-Fuji"],
    "靜岡":["静岡","Shizuoka"],
    "掛川":["掛川","Kakegawa"],
    "濱松":["浜松","Hamamatsu"],
    "豐橋":["豊橋","Toyohashi"],
    "三河安城":["三河安城","Mikawa-Anjo"],
    "名古屋":["名古屋","Nagoya"],
    "岐阜羽島":["岐阜羽島","Gifu-Hashima"],
    "米原":["米原","Maibara"],
    "京都":["京都","Kyoto"],
    "新大阪":["新大阪","Shin-Osaka"],
    "新神戶":["新神戸","Shin-Kobe"],
    "西明石":["西明石","Nishi-Akashi"],
    "姬路":["姫路","Himeji"],
    "相生":["相生","Aioi"],
    "岡山":["岡山","Okayama"],
    "新倉敷":["新倉敷","Shin-Kurashiki"],
    "福山":["福山","Fukuyama"],
    "新尾道":["新尾道","Shin-Onomichi"],
    "三原":["三原","Mihara"],
    "東廣島":["東広島","Higashi-Hiroshima"],
    "廣島":["広島","Hiroshima"],
    "新岩國":["新岩国","Shin-Iwakuni"],
    "德山":["徳山","Tokuyama"],
    "新山口":["新山口","Shin-Yamaguchi"],
    "厚狹":["厚狭","Asa"],
    "新下關":["新下関","Shin-Shimonoseki"],
    "小倉":["小倉","Kokura"],
    "博多":["博多","Hakata"],
    "新鳥栖":["新鳥栖","Shin-Tosu"],
    "久留米":["久留米","Kurume"],
    "筑後船小屋":["筑後船小屋","Chikugo-Funagoya"],
    "新大牟田":["新大牟田","Shin-Omuta"],
    "新玉名":["新玉名","Shin-Tamana"],
    "熊本":["熊本","Kumamoto"],
    "新八代":["新八代","Shin-Yatsushiro"],
    "新水俁":["新水俣","Shin-Minamata"],
    "出水":["出水","Izumi"],
    "川内":["川内","Sendai"],
    "鹿兒島中央":["鹿児島中央","Kagoshima-Chuo"],
    "武雄溫泉":["武雄温泉","Takeo-Onsen"],
    "嬉野溫泉":["嬉野温泉","Ureshino-Onsen"],
    "新大村":["新大村","Shin-Omura"],
    "諫早":["諫早","Isahaya"],
    "長崎":["長崎","Nagasaki"],
    "上野":["上野","Ueno"],
    "大宮":["大宮","Omiya"],
    "小山":["小山","Oyama"],
    "宇都宮":["宇都宮","Utsunomiya"],
    "那須鹽原":["那須塩原","Nasushiobara"],
    "新白河":["新白河","Shin-Shirakawa"],
    "郡山":["郡山","Koriyama"],
    "福島":["福島","Fukushima"],
    "白石藏王":["白石蔵王","Shiroishi-Zao"],
    "仙台":["仙台","Sendai"],
    "古川":["古川","Furukawa"],
    "栗駒高原":["くりこま高原","Kurikoma-Kogen"],
    "一之關":["一ノ関","Ichinoseki"],
    "水澤江刺":["水沢江刺","Mizusawa-Esashi"],
    "北上":["北上","Kitakami"],
    "新花卷":["新花巻","Shin-Hanamaki"],
    "盛岡":["盛岡","Morioka"],
    "岩手沼宮內":["いわて沼宮内","Iwate-Numakunai"],
    "二戶":["二戸","Ninohe"],
    "八戶":["八戸","Hachinohe"],
    "七戶十和田":["七戸十和田","Shichinohe-Towada"],
    "新青森":["新青森","Shin-Aomori"],
    "奧津輕今別":["奥津軽いまべつ","Okutsugaru-Imabetsu"],
    "木古內":["木古内","Kikonai"],
    "新函館北斗":["新函館北斗","Shin-Hakodate-Hokuto"],
    "熊谷":["熊谷","Kumagaya"],
    "本庄早稻田":["本庄早稲田","Honjo-Waseda"],
    "高崎":["高崎","Takasaki"],
    "上毛高原":["上毛高原","Jomo-Kogen"],
    "越後湯澤":["越後湯沢","Echigo-Yuzawa"],
    "浦佐":["浦佐","Urasa"],
    "長岡":["長岡","Nagaoka"],
    "燕三條":["燕三条","Tsubame-Sanjo"],
    "新潟":["新潟","Niigata"],
    "安中榛名":["安中榛名","Annaka-Haruna"],
    "輕井澤":["軽井沢","Karuizawa"],
    "佐久平":["佐久平","Sakudaira"],
    "上田":["上田","Ueda"],
    "長野":["長野","Nagano"],
    "飯山":["飯山","Iiyama"],
    "上越妙高":["上越妙高","Joetsumyoko"],
    "糸魚川":["糸魚川","Itoigawa"],
    "黑部宇奈月溫泉":["黒部宇奈月温泉","Kurobe-Unazukionsen"],
    "富山":["富山","Toyama"],
    "新高岡":["新高岡","Shin-Takaoka"],
    "金澤":["金沢","Kanazawa"],
    "小松":["小松","Komatsu"],
    "加賀溫泉":["加賀温泉","Kagaonsen"],
    "蘆原溫泉":["芦原温泉","Awaraonsen"],
    "福井":["福井","Fukui"],
    "越前武生":["越前たけふ","Echizen-Takefu"],
    "敦賀":["敦賀","Tsuruga"],
    "米澤":["米沢","Yonezawa"],
    "高畠":["高畠","Takahata"],
    "赤湯":["赤湯","Akayu"],
    "上山溫泉":["かみのやま温泉","Kaminoyama-Onsen"],
    "山形":["山形","Yamagata"],
    "天童":["天童","Tendo"],
    "櫻桃東根":["さくらんぼ東根","Sakurambo-Higashine"],
    "村山":["村山","Murayama"],
    "大石田":["大石田","Oishida"],
    "新庄":["新庄","Shinjo"],
    "雫石":["雫石","Shizukuishi"],
    "田澤湖":["田沢湖","Tazawako"],
    "角館":["角館","Kakunodate"],
    "大曲":["大曲","Omagari"],
    "秋田":["秋田","Akita"]};


  // ---------- 翻譯 ----------
  const RX = /[\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff\uff01-\uff60]/;   // 有中日文字（或全形符號）才需要翻
  const CAP = '([\\s\\S]+?)', NUM = '([\\w?.:,+\\-]+)', esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const PT = P.map(([z, j, e]) => {
    const order = []; const src = z.replace(/\{(\d)(#?)\}|([^{]+|\{)/g, (m, d, n, lit) => { if (d != null) { order.push(+d); return n ? NUM : CAP; } return esc(lit); });
    return { re: new RegExp('^' + src + '$'), order, out: I ? e : j, len: z.replace(/\{\d#?\}/g, '').length };
  }).sort((a, b) => b.len - a.len);
  const SEP = I ? { '｜': ' | ', '・': ' · ', '、': ', ', '，': ', ', '／': ' / ', '。': '. ' } : { '｜': '｜', '・': '・', '、': '、', '，': '、', '／': '／', '。': '。' };
  const C = new Map(), OUT = new Set(), MISS = new Set();
  const word = s => { const e = E[s]; if (e) return e[I]; const st = ST[s]; if (st) return st[I]; if (I && KANA[s]) return KANA[s]; return null; };
  function core(s) {
    const w = /^(\s*)([\s\S]*?)(\s*)$/.exec(s); if (w[1] || w[3]) return w[2] ? w[1] + tx(w[2]) + w[3] : s;
    let r = word(s); if (r != null) return r;
    for (const sp of ['\n', '｜']) if (s.includes(sp)) return s.split(sp).map(tx).join(sp === '\n' ? '\n' : SEP[sp]);
    for (const p of PT) { const m = p.re.exec(s); if (m) return p.out.replace(/\{(\d)#?\}/g, (_, d) => tx(m[p.order.indexOf(+d) + 1])); }
    // 前後的符號（⚠ 🎛 ▾ 之類）先拿掉再翻
    const pre = /^([^\p{L}\p{N}\s（「〈《(\[]+\s*)([\s\S]+)$/u.exec(s); if (pre) { const t = tx(pre[2]); if (t !== pre[2]) return pre[1] + t; }
    const suf = /^([\s\S]+?)(\s*[^\p{L}\p{N}\s）」〉》)\]！。？]+)$/u.exec(s); if (suf) { const t = tx(suf[1]); if (t !== suf[1]) return t + suf[2]; }
    for (const sp of ['・', '、', '，', '／']) if (s.includes(sp)) { const parts = s.split(sp); if (parts.length > 1 && parts.every(x => x)) { const o = parts.map(tx); if (o.some((x, i) => x !== parts[i])) return o.join(SEP[sp]); } }
    if (/\s/.test(s)) { const parts = s.split(/(\s+)/); const o = parts.map(x => /\S/.test(x) ? tx(x) : x); if (o.some((x, i) => x !== parts[i])) return o.join(''); }
    if (/[\u3040-\u30ff\u3400-\u9fff]/.test(s)) MISS.add(s);
    return s;
  }
  function tx(s) {
    if (I == null || LANG === 'zh' || typeof s !== 'string' || !RX.test(s) || OUT.has(s)) return s;
    let r = C.get(s); if (r !== undefined) return r;
    r = core(s); if (C.size > 6000) { C.clear(); OUT.clear(); } C.set(s, r); OUT.add(r); return r;
  }
  const sn = n => (LANG === 'zh' || !ST[n]) ? n : ST[n][I];
  window.SKI18N = { lang: LANG, set, t: tx, sn, langs: LANGS, missing: () => [...MISS] };

  // ---------- 設定選單裡的語言選項（等設定選單建好再插進去） ----------
  const LBL = { zh: ['語言', '切換後會重新載入頁面'], ja: ['言語', '切り替えるとページを再読み込みします'], en: ['Language', 'The page reloads after switching'] }[LANG];
  const addPicker = () => {
    const bx = document.querySelector('#sett .bx'); if (!bx || bx.querySelector('.lg')) return;
    const css = document.createElement('style');
    css.textContent = '#sett .lg{display:flex;gap:6px;padding:6px 0 4px}#sett .lg button{flex:1;height:38px;border-radius:10px;background:#e4dcc8;color:#444;font-weight:800;font-size:14px}#sett .lg button[aria-pressed=true]{background:#1d5bc4;color:#fff}#sett .lgn{margin:0 0 2px;font-size:12px;color:var(--sub)}';
    document.head.appendChild(css);
    const h = document.createElement('h3'); h.textContent = LBL[0] + (LANG === 'en' ? '' : ' · Language');
    const row = document.createElement('div'); row.className = 'lg'; row.setAttribute('role', 'group'); row.setAttribute('aria-label', 'Language');
    for (const [l, t] of [['zh', '中文'], ['ja', '日本語'], ['en', 'English']]) { const b = document.createElement('button'); b.type = 'button'; b.dataset.l = l; b.setAttribute('lang', l === 'zh' ? 'zh-Hant' : l); b.textContent = t; b.setAttribute('aria-pressed', l === LANG); b.onclick = () => { if (l !== LANG) set(l); }; row.appendChild(b); }
    const n = document.createElement('p'); n.className = 'lgn'; n.textContent = LBL[1];
    const h2 = bx.querySelector('h2'); const at = h2 ? h2.nextSibling : bx.firstChild; bx.insertBefore(h, at); bx.insertBefore(row, at); bx.insertBefore(n, at);
  };
  const whenReady = f => document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', f) : f();
  whenReady(() => { addPicker(); if (!document.querySelector('#sett .lg')) setTimeout(addPicker, 500); });

  if (LANG === 'zh') return;

  // ---------- ja／en：翻譯畫面 ----------
  const html = document.documentElement; html.lang = LANG;
  if (LANG === 'ja') {
    const lk = document.createElement('link'); lk.rel = 'stylesheet'; lk.href = 'https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@500;800&display=swap'; document.head.appendChild(lk);
    const st = document.createElement('style'); st.textContent = 'html:lang(ja) body,html:lang(ja) button,html:lang(ja) input{font-family:"Noto Sans JP","Noto Sans TC",system-ui,sans-serif}'; document.head.appendChild(st);
  }
  if (LANG === 'en') { const st = document.createElement('style'); st.textContent = 'html:lang(en) .side button{font-size:11.5px;padding:0 2px;letter-spacing:-.01em}html:lang(en) .brand b{letter-spacing:.03em}'; document.head.appendChild(st); }
  const ATTRS = ['title', 'aria-label', 'placeholder', 'alt'], SKIP = new Set(['SCRIPT', 'STYLE', 'TEXTAREA', 'NOSCRIPT']);
  const getA = Element.prototype.getAttribute, setA = Element.prototype.setAttribute;
  const doText = n => { const p = n.parentNode; if (p && SKIP.has(p.nodeName)) return; const v = n.data; if (!RX.test(v)) return; const t = tx(v); if (t !== v) n.data = t; };
  const doAttr = (el, a) => { const v = getA.call(el, a); if (v && RX.test(v)) { const t = tx(v); if (t !== v) setA.call(el, a, t); } };
  const doEl = el => { if (SKIP.has(el.nodeName)) return; for (const a of ATTRS) doAttr(el, a);
    const tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n; while ((n = tw.nextNode())) doText(n);
    if (el.querySelectorAll) for (const c of el.querySelectorAll('[title],[aria-label],[placeholder],[alt]')) for (const a of ATTRS) doAttr(c, a); };
  const doNode = n => { if (n.nodeType === 3) doText(n); else if (n.nodeType === 1) doEl(n); };
  new MutationObserver(recs => { for (const r of recs) {
    if (r.type === 'childList') r.addedNodes.forEach(doNode); else if (r.type === 'characterData') doText(r.target); else if (r.type === 'attributes') doAttr(r.target, r.attributeName); } })
    .observe(document, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTRS });
  whenReady(() => { doEl(document.documentElement); });
  // 對話框
  for (const f of ['alert', 'confirm', 'prompt']) { const o = window[f]; if (typeof o === 'function') window[f] = function (m, ...a) { return o.call(this, tx(m), ...a); }; }
  // 地圖 canvas 上的字（站名等）：只翻接在頁面上的 canvas
  const CP = window.CanvasRenderingContext2D && CanvasRenderingContext2D.prototype;
  if (CP) for (const f of ['fillText', 'strokeText', 'measureText']) { const o = CP[f]; CP[f] = function (t, ...a) { return o.call(this, typeof t === 'string' && this.canvas && this.canvas.isConnected ? tx(t) : t, ...a); }; }
})();
