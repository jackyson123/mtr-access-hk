# 港鐵無障礙出行王

免費、唔使登入嘅港鐵無障礙出行工具：站對站路線、升降機出口、無障礙洗手間、大字模式、廣東話朗讀、收藏常用路線（localStorage）。

- 主站：https://mtr-access-hk.vercel.app/
- 後備站（GitHub Pages）：https://jackyson123.github.io/mtr-access-hk/

## 🔄 立即更新升降機警告

升降機維修警告卡有「🔄 立即更新升降機警告」掣，唔使等 GitHub Actions 自動排程（免費排程有時會遲甚至唔跑）：

- **主站（Vercel）**：㩒掣會經 `api/lift-works.js` 即時向[港鐵官方升降機維修公布](https://www.mtr.com.hk/en/customer/services/lift_replacement.html)抓最新警告，即刻更新畫面同路線／車站結果入面嘅警告，並顯示更新時間。
- **後備站（GitHub Pages）**：冇 server API，㩒掣會重新載入最新發布嘅 `lift-works.json`（唔用瀏覽器快取），畫面會講明係「最新發布版本」，唔會扮即時抓取。
- 更新失敗（冇網絡、港鐵頁抓唔到或者解析唔到）會保留原本警告，唔會清空，並喺掣下面講明失敗。

GitHub Actions 每日自動檢查仍然保留做後備，更新 `data.json`、`lift-works.json` 同 `index.html`。

資料來源：港鐵開放數據（DATA.GOV.HK）同港鐵官方升降機維修公布。設施會變，出發前請向車站確認；查唔到嘅資料會寫「官方未公布」。

發現資料有錯？歡迎開 Issue 更正（眾包維護）。資料 JSON：`data.json`，歡迎其他人攞去用，請註明來源。
