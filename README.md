<div align="center">

# 🚄 新幹線島 Shinkansen Island

**全日本新幹線即時列車地圖** — 依官方時刻表，在真實軌道上顯示此刻每一班新幹線

[**▶ 立即開啟 miku-ouo.github.io/shinkansen-island**](https://miku-ouo.github.io/shinkansen-island/)

手機、電腦瀏覽器皆可使用，免安裝

<img src="docs/og.jpg" width="800" alt="新幹線島預覽">

</div>

---

## 功能

| | |
|---|---|
| 🗾 **全線路即時地圖** | 東海道、山陽、九州、西九州、東北、北海道、上越、北陸、山形、秋田，十條新幹線、約 1,100 班列車同時在地圖上行駛 |
| 🕐 **真實時刻表** | 平日／週六／週日各自的時刻表，列車依發車、到站時間在軌道上加減速；可 1×、10×、60×、300× 快轉 |
| 🚅 **各車系外觀** | N700S、N700A、800、500、E5／H5、E6、E7／W7、E8、E2 等，依時刻表推定車系與編組數 |
| 🎥 **3D 跟車** | 點任何一班車，地圖直接放大飛進 3D：真實地形高程、國土地理院航空照片地面、建築與道路、高架／隧道／橋梁、即時天氣（雨、雪、陰天） |
| 🏯 **118 站車站 3D** | 點地圖上的車站，就能飛進那個車站的 3D 樣貌：真實位置的月台、雨棚、站房，停車列車會開進月台股道、通過列車走中間的通過線 |
| 🌙 **日夜變化** | 白天衛星地形、晚上城市夜景；3D 的太陽位置、窗戶燈光隨時間變化 |
| 🎹 **鋼琴配樂** | 巴哈、蕭邦等古典鋼琴曲（CC0／公眾領域錄音），下雨時自動換成〈雨滴〉 |

## 畫面

<table>
<tr>
<td align="center"><img src="docs/map-train.jpg" width="240"><br>點列車看行駛資訊</td>
<td align="center"><img src="docs/map-night.jpg" width="240"><br>夜晚的城市燈光</td>
<td align="center"><img src="docs/3d-aerial.jpg" width="240"><br>3D 空拍跟車</td>
</tr>
<tr>
<td align="center"><img src="docs/3d-side.jpg" width="240"><br>3D 側拍</td>
<td align="center"><img src="docs/3d-aerial2.jpg" width="240"><br>田園與隧道口</td>
<td align="center"><img src="docs/station-tokyo.jpg" width="240"><br>東京站 3D</td>
</tr>
<tr>
<td align="center"><img src="docs/station-kanazawa.jpg" width="240"><br>金澤站 もてなしドーム</td>
<td align="center"><img src="docs/station-kyoto.jpg" width="240"><br>京都站</td>
<td align="center"><img src="docs/map-day.jpg" width="240"><br>全日本總覽</td>
</tr>
</table>

## 使用方式

- **看列車**：點地圖上的列車，或按右上角 🔀 隨機挑一班
- **3D 跟車**：列車卡片按「3D 跟車」；左下角切換 空拍／追車／側拍／車頭 視角，單指拖曳旋轉、雙指縮放
- **看車站**：點車站名稱 → 「3D 看車站」，可切換 空拍／月台／全景
- **時間**：底部 1×／10×／60×／300× 快轉，「現在」回到即時

## 技術概要

- 純前端靜態網頁（HTML + JavaScript），不需要伺服器；3D 使用 [three.js](https://threejs.org/)
- 3D 世界切成約 1 公里的區塊，在背景執行緒（Web Worker）建好地形、航照、建築、軌道與車站，主畫面每幀只放入一小塊，進入 3D 約 1 秒內出畫面且不卡頓
- 軌道縱斷面（高架、隧道、橋梁高度）事先依 30 m 高程計算，最大坡度限制在 16‰（迷你新幹線 35‰）
- 車站月台、雨棚、站房來自 OpenStreetMap，股道配置依實際軌道位置對齊
- 3D 視角：空拍、追車、側拍、駕駛室（車頭／車尾，含儀表螢幕）、靠窗座位；可暫停、倒轉、快轉
- 天氣：雨天地面變暗變濕、雪區與下雪時地面積雪、起霧；夜間車頭燈照亮前方、車站點燈
- 終點站的列車會在月台折返成下一班，或回送進 20 處車輛基地與 17 站的留置線（大井、鳥飼、博多総合車両所、新幹線総合車両ベース等）；回送路線、基地股道依 OpenStreetMap 的實際軌道，以路網搜尋求出（含進基地的折返），停放位置依股道長度分配
- 東京、品川、名古屋、京都、岡山、廣島、小倉、大宮、仙台、新潟等 27 站周邊使用國土交通省 PLATEAU 的 LOD2 建築模型（多數附真實外牆貼圖），事先轉換成輕量格式，進入該區域才載入

## 資料來源與授權

| 項目 | 來源 | 授權 |
|---|---|---|
| 時刻表 | 駅探 ekitan.com 新幹線時刻表 | 個人非商業用途整理 |
| 軌道與車站位置 | 國土交通省 國土數值情報 鉄道データ（N02）| 国土数値情報利用約款 |
| 航空照片 | 国土地理院 シームレス空中写真 | 出典：国土地理院 |
| 車站、建築與道路 | © OpenStreetMap contributors（含 OpenFreeMap 向量圖磚）| ODbL |
| 車站周邊 3D 建築（27 站，含外牆照片貼圖） | 國土交通省 Project PLATEAU 3D 都市模型 | CC BY 4.0（出典：国土交通省 Project PLATEAU） |
| 東海道新幹線列車延誤 | JR東海「東海道新幹線旅客案内」公開資料（每 5 分鐘轉存一次） | 出典：JR東海 |
| 各站上下車人數 | 國土交通省「國土數值情報（駅別乗降客数データ）」2023 年度值；北陸新幹線延伸區間與嬉野溫泉為估計值 | 出典：「国土数値情報（駅別乗降客数データ）」（国土交通省） |
| 高程 | AWS Terrain Tiles（Mapzen） | 各來源開放授權 |
| 全球底圖 | NASA Blue Marble／Black Marble | NASA 開放資料 |
| 天氣 | Open-Meteo | CC BY 4.0 |
| 配樂 | Kimiko Ishizaka《Open Goldberg Variations》、Musopen Chopin Collection 等 | CC0／公眾領域 |

## 注意事項

- 列車位置依時刻表推算，**不是即時 GPS**，誤點、臨時列車不會反映
- 車系依時刻表備註與常態運用推定，可能與當天實際車輛不同
- 高架與隧道依地形推算、車站外觀依開放資料與風格設定，僅供示意
- 折返、回送與車輛基地停放是依時刻表推算的合理運用，並非各公司實際的車輛運用表
- 延誤目前只有東海道新幹線（含直通列車）：由 GitHub Actions 每 5 分鐘讀取 JR 東海公開的列車走行位置，可能落後實際約 5～15 分鐘；其他路線仍照時刻表
- 音效全部在瀏覽器即時合成（行駛聲、風切、隧道、會車、車門與發車提示音為原創），未使用任何鐵路公司的音源
- 本專案為個人作品，與 JR 各公司無關

## 授權

**© 2026 Miku-OuO，保留一切權利。** 本專案公開原始碼供檢視，但**不是開放原始碼**：
未經作者書面同意，禁止複製、修改、重新發布、架設鏡像網站或商業使用。
第三方資料（OpenStreetMap、PLATEAU、國土地理院等）依各自授權，詳見 [LICENSE](LICENSE)。

---

<div align="center">

Made by [Miku-OuO](https://github.com/Miku-OuO) · 靈感來自台灣鐵道即時地圖「軌島」

</div>
