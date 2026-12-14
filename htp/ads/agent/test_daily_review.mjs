// Runs daily-review.js against fake Google Ads data with AdsApp, UrlFetchApp and
// Telegram mocked. No network. Usage: node htp/ads/agent/test_daily_review.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';

const here = path.dirname(fileURLToPath(import.meta.url));
const SRC = fs.readFileSync(path.join(here, 'daily-review.js'), 'utf8');

const mi = (v) => String(Math.round(v * 1e6));
const day = (n) => `2026-11-${String(n).padStart(2, '0')}`;

function fixtures({ budget = 150000 } = {}) {
  const leadDays = [12, 15, 18, 19];
  const campaignDays = [];
  for (let n = 7; n <= 19; n++) {
    campaignDays.push({
      campaign: { id: '111', name: 'Werich', status: 'ENABLED' },
      campaignBudget: { amountMicros: mi(n === 19 ? budget : 150000) },
      segments: { date: day(n) },
      metrics: { costMicros: mi(140000), clicks: '10', impressions: '60', conversions: leadDays.includes(n) ? 1 : 0 },
    });
  }
  const adGroupDays = [];
  for (let n = 13; n <= 19; n++) {
    for (const [name, cost, clicks] of [['Nhom kinh', 84000, 6], ['Cua cuon', 28000, 2], ['Sua chua', 28000, 2]]) {
      adGroupDays.push({
        campaign: { name: 'Werich' },
        adGroup: { name },
        segments: { date: day(n) },
        metrics: { costMicros: mi(cost), clicks: String(clicks), impressions: '20' },
      });
    }
  }
  for (const n of [11, 12]) {
    adGroupDays.push({
      campaign: { name: 'Werich' },
      adGroup: { name: 'Cua keo' },
      segments: { date: day(n) },
      metrics: { costMicros: mi(800000), clicks: '90', impressions: '400' },
    });
  }
  const keywords = [
    { adGroup: { name: 'Sua chua' }, adGroupCriterion: { criterionId: '1', keyword: { text: 'sửa cửa cuốn', matchType: 'PHRASE' }, approvalStatus: 'UNDER_REVIEW', qualityInfo: {} } },
    { adGroup: { name: 'Nhom kinh' }, adGroupCriterion: { criterionId: '2', keyword: { text: 'cửa nhôm kính cần thơ', matchType: 'EXACT' }, approvalStatus: 'APPROVED', qualityInfo: { qualityScore: 3, postClickQualityScore: 'BELOW_AVERAGE', searchPredictedCtr: 'AVERAGE', creativeQualityScore: 'ABOVE_AVERAGE' } } },
    { adGroup: { name: 'Cua keo' }, adGroupCriterion: { criterionId: '3', keyword: { text: 'lắp cửa kéo cần thơ', matchType: 'EXACT' }, approvalStatus: 'APPROVED', qualityInfo: { qualityScore: 7 } } },
  ];
  const keywordStats = [
    { adGroup: { name: 'Nhom kinh' }, adGroupCriterion: { criterionId: '2', keyword: { text: 'cửa nhôm kính cần thơ', matchType: 'EXACT' } }, segments: { date: day(12) }, metrics: { costMicros: mi(1600000), clicks: '200' } },
    { adGroup: { name: 'Cua cuon' }, adGroupCriterion: { criterionId: '4', keyword: { text: 'cửa cuốn cần thơ', matchType: 'PHRASE' } }, segments: { date: day(12) }, metrics: { costMicros: mi(200000), clicks: '30', conversions: 1 } },
  ];
  const T = (term, status, group, n, clicks, cost, conv = 0) => ({
    searchTermView: { searchTerm: term, status },
    campaign: { id: '111', name: 'Werich' },
    adGroup: { name: group },
    segments: { date: day(n) },
    metrics: { impressions: String(clicks * 5 + 2), clicks: String(clicks), costMicros: mi(cost), conversions: conv },
  });
  const termDays = [
    T('cửa cuốn hà nội', 'NONE', 'Cua cuon', 14, 2, 9000),
    T('cửa cuốn hà nội', 'NONE', 'Sua chua', 15, 1, 4000),
    T('cua cuon ha noi', 'NONE', 'Cua cuon', 16, 1, 2000),
    T('cách sửa cửa cuốn', 'NONE', 'Sua chua', 16, 1, 4000),
    T('thợ sửa cửa cuốn tuyển dụng', 'NONE', 'Sua chua', 13, 1, 3000),
    T('cửa nhôm kính chung cư cần thơ', 'NONE', 'Nhom kinh', 17, 1, 5000),
    T('cửa cuốn chất lượng cao', 'NONE', 'Cua cuon', 19, 1, 5000),
    T('sửa cửa cuốn bình thủy', 'NONE', 'Sua chua', 15, 1, 4000, 1),
    T('sửa cửa cuốn ninh kiều', 'NONE', 'Sua chua', 12, 1, 4000, 1),
    T('sửa cửa cuốn ninh kiều', 'NONE', 'Sua chua', 13, 1, 4000, 1),
    T('sửa cửa cuốn ninh kiều', 'NONE', 'Sua chua', 14, 1, 4000, 1),
    T('cửa cuốn austdoor', 'NONE', 'Cua cuon', 18, 1, 5000),
    T('lắp cửa kéo cần thơ', 'ADDED', 'Cua keo', 18, 3, 15000, 1),
    T('cửa kéo inox cần thơ', 'NONE', 'Nhom kinh', 19, 1, 6000),
    T('cửa nhôm', 'NONE', 'Nhom kinh', 12, 40, 300000),
    T('cửa nhôm', 'NONE', 'Nhom kinh', 14, 25, 220000),
    T('cho thuê cửa cuốn', 'NONE', 'Cua cuon', 17, 1, 6000),
    T('cửa nhôm xingfa', 'NONE', 'Nhom kinh', 8, 60, 600000), // before tracking went live
    // Already blocked by existing negatives: never suggested, never sent to the AI
    T('nhôm kính hoà mỹ', 'NONE', 'Sua chua', 9, 0, 0), // campaign phrase "hoà mỹ"
    T('cửa kéo sắt cũ', 'NONE', 'Sua chua', 9, 0, 0), // linked shared list phrase "sắt cũ"
    T('cường lực kính cửa', 'NONE', 'Nhom kinh', 16, 1, 5000), // linked shared list broad "kính cường lực"
    T('cửa cuốn giá rẻ', 'NONE', 'Cua cuon', 16, 1, 5000), // ad-group exact negative in Cua cuon only
    T('cửa cuốn giá rẻ', 'NONE', 'Nhom kinh', 16, 1, 5000), // ...so this one is still open
  ];
  return {
    campaignDays,
    campaignShare: [{ campaign: { id: '111' }, metrics: { searchBudgetLostImpressionShare: 0.25 } }],
    adGroupDays,
    keywords,
    keywordStats,
    termDays,
    conversionActions: [
      ...['Phone call lead', 'Contact', 'Request quote', 'Website (web) call_click', 'Website (web) zalo_click', 'Website (web) form_submit'].map((name) => ({ conversionAction: { name, type: 'GOOGLE_ANALYTICS_4_CUSTOM', primaryForGoal: true } })),
      { conversionAction: { name: 'Gọi điện (Ads tag)', type: 'WEBPAGE', primaryForGoal: true } },
      { conversionAction: { name: 'Clicks to call', type: 'CLICK_TO_CALL', primaryForGoal: false } },
      { conversionAction: { name: 'Local actions - Other engagements', type: 'GOOGLE_HOSTED', primaryForGoal: false } },
    ],
    pageClicks: [
      { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/lp/sua-cua-cuon-can-tho' }, metrics: { clicks: '12', costMicros: mi(80000) } },
      { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/lp/sua-cua-cuon-can-tho/?utm_source=google' }, metrics: { clicks: '3', costMicros: mi(20000) } },
      { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/lp/cua-nhom-kinh-can-tho' }, metrics: { clicks: '40', costMicros: mi(250000) } },
      { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/lp/cua-keo-can-tho' }, metrics: { clicks: '5', costMicros: mi(30000) } },
      { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/lp/bang-gia-cua-keo-can-tho' }, metrics: { clicks: '0', costMicros: '0' } },
      // Old pages outside /lp: one only before the 12/11 switch, one still getting clicks after it.
      { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/cua-cuon-can-tho?utm_source=google' }, segments: { date: '2026-11-11' }, metrics: { clicks: '3', costMicros: mi(15000) } },
      { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/cua-cuon-can-tho?utm_source=google' }, segments: { date: '2026-11-12' }, metrics: { clicks: '1', costMicros: mi(5000) } },
      { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/cua-cuon-can-tho?utm_source=google' }, segments: { date: '2026-11-17' }, metrics: { clicks: '0', costMicros: '0' } },
      { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/cua-nhom-kinh-can-tho' }, segments: { date: '2026-11-16' }, metrics: { clicks: '2', costMicros: mi(12000) } },
    ],
    pageTaps: [
      // The GA4 import and a native tag count the same 2 taps: 2, not 4.
      { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/lp/sua-cua-cuon-can-tho' }, segments: { conversionActionName: 'Website (web) call_click' }, metrics: { allConversions: 2 } },
      { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/lp/sua-cua-cuon-can-tho/?utm_source=google' }, segments: { conversionActionName: 'Gọi điện (Ads tag)' }, metrics: { allConversions: 2 } },
      { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/lp/sua-cua-cuon-can-tho' }, segments: { conversionActionName: 'Website (web) zalo_click' }, metrics: { allConversions: 1 } },
      { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/lp/sua-cua-cuon-can-tho' }, segments: { conversionActionName: 'Clicks to call' }, metrics: { allConversions: 3 } },
      { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/lp/cua-keo-can-tho' }, segments: { conversionActionName: 'Website (web) form_submit' }, metrics: { allConversions: 1 } },
      // Maps engagement credited to the ad's page: not a tap on the page.
      { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/lp/cua-nhom-kinh-can-tho' }, segments: { conversionActionName: 'Local actions - Other engagements' }, metrics: { allConversions: 17 } },
    ],
    adCalls: [
      { campaign: { id: '111' }, segments: { clickType: 'CALLS' }, metrics: { clicks: '2' } },
      { campaign: { id: '222' }, segments: { clickType: 'CALLS' }, metrics: { clicks: '1' } },
    ],
    negCampaign: [{ campaign: { id: '111' }, campaignCriterion: { keyword: { text: 'hoà mỹ', matchType: 'PHRASE' } } }],
    negAdGroup: [{ campaign: { id: '111' }, adGroup: { name: 'Cua cuon' }, adGroupCriterion: { keyword: { text: 'cửa cuốn giá rẻ', matchType: 'EXACT' } } }],
    negShared: [
      { sharedSet: { id: '7' }, sharedCriterion: { keyword: { text: 'sắt cũ', matchType: 'PHRASE' } } },
      { sharedSet: { id: '7' }, sharedCriterion: { keyword: { text: 'kính cường lực', matchType: 'BROAD' } } },
      { sharedSet: { id: '8' }, sharedCriterion: { keyword: { text: 'austdoor', matchType: 'PHRASE' } } }, // list not linked
    ],
    negSharedLinks: [{ campaign: { id: '111' }, sharedSet: { id: '7' } }],
    liveAds: [
      { campaign: { name: 'Werich' }, adGroup: { name: 'Cua cuon' }, adGroupAd: { ad: { finalUrls: ['https://hungthanhphat.vn/lp/cua-cuon-can-tho?utm_source=google'] } } },
      { campaign: { name: 'Werich' }, adGroup: { name: 'Nhom kinh' }, adGroupAd: { ad: { finalUrls: ['https://hungthanhphat.vn/lp/cua-nhom-kinh-can-tho'] } } },
    ],
    sitelinksAdGroup: [
      { campaign: { name: 'Werich' }, adGroup: { name: 'Cua keo' }, asset: { sitelinkAsset: { linkText: 'Bảng giá cửa kéo' }, finalUrls: ['https://hungthanhphat.vn/lp/bang-gia-cua-keo-can-tho?utm_content=sitelink'] } },
    ],
    sitelinksCampaign: [],
    sitelinksAccount: [],
  };
}

const AI = {
  'cửa cuốn austdoor': { verdict: 'unsure', ad_group: 'Cua cuon', reason: 'Do you install Austdoor?' },
  'cửa kéo inox cần thơ': { verdict: 'promote', ad_group: 'Cua keo', reason: 'clear install buyer' },
  'cho thuê cửa cuốn': { verdict: 'block', ad_group: 'Cua cuon', reason: 'rental, not a buyer' },
};

const resp = (code, body) => ({ getResponseCode: () => code, getContentText: () => body });

function run({ cfg = {}, today = '2026-11-19', fx = fixtures(), gemini = 'ok', preview = false, failQuery = null, telegramCode = 200, intakeCode = 202 } = {}) {
  const sent = [];
  const prompts = [];
  const negatives = [];
  const queries = [];
  const calls = [];
  const intake = [];
  const sleeps = [];
  // telegramCode may be a list: one status per call, the last one repeating.
  const tgCodes = [].concat(telegramCode);
  const sandbox = {
    Logger: { log: () => {} },
    Utilities: { formatDate: () => today, sleep: (ms) => sleeps.push(ms) },
    AdsApp: {
      currentAccount: () => ({ getTimeZone: () => 'Asia/Ho_Chi_Minh' }),
      getExecutionInfo: () => ({ isPreview: () => preview }),
      search: (q) => {
        queries.push(q);
        const from = q.match(/FROM (\w+)/)[1];
        if (from === failQuery) throw new Error('Unrecognized field');
        let rows =
          from === 'campaign'
            ? q.includes('search_budget_lost') ? fx.campaignShare : q.includes('click_type') ? fx.adCalls : fx.campaignDays
            : from === 'ad_group_criterion'
              ? q.includes('negative = TRUE') ? fx.negAdGroup : fx.keywords
              : {
                  landing_page_view: q.includes('conversion_action_name') ? fx.pageTaps : fx.pageClicks,
                  ad_group: fx.adGroupDays,
                  keyword_view: fx.keywordStats,
                  search_term_view: fx.termDays,
                  conversion_action: fx.conversionActions,
                  campaign_criterion: fx.negCampaign,
                  shared_criterion: fx.negShared,
                  campaign_shared_set: fx.negSharedLinks,
                  ad_group_ad: fx.liveAds,
                  ad_group_asset: fx.sitelinksAdGroup,
                  campaign_asset: fx.sitelinksCampaign,
                  customer_asset: fx.sitelinksAccount,
                }[from];
        const m = q.match(/BETWEEN '([\d-]+)' AND '([\d-]+)'/);
        if (m) rows = rows.filter((r) => !r.segments || !r.segments.date || (r.segments.date >= m[1] && r.segments.date <= m[2]));
        let i = 0;
        return { hasNext: () => i < rows.length, next: () => rows[i++] };
      },
      campaigns: () => ({
        withIds: (ids) => ({
          get: () => {
            let done = false;
            return { hasNext: () => !done, next: () => ((done = true), { createNegativeKeyword: (t) => negatives.push({ id: ids[0], t }) }) };
          },
        }),
      }),
    },
    UrlFetchApp: {
      fetch: (url, opts) => {
        if (url === 'https://ads.187-77-133-39.sslip.io/intake') {
          calls.push('intake');
          intake.push({ headers: opts.headers, body: JSON.parse(opts.payload) });
          return resp(intakeCode, intakeCode === 202 ? '{"ok":true}' : 'Bad Gateway');
        }
        if (url.startsWith('https://api.telegram.org/botTEST/sendMessage')) {
          calls.push('telegram');
          const code = tgCodes.length > 1 ? tgCodes.shift() : tgCodes[0];
          if (code === 200) sent.push(JSON.parse(opts.payload));
          return resp(code, code === 200 ? '{"ok":true}' : '{"ok":false,"description":"Unauthorized"}');
        }
        if (url.includes('generativelanguage.googleapis.com')) {
          assert.equal(opts.headers['x-goog-api-key'], 'KEY');
          const body = JSON.parse(opts.payload);
          const prompt = body.contents[0].parts[0].text;
          prompts.push(prompt);
          if (gemini === '404') return resp(404, '{"error":{"message":"model not found"}}');
          const terms = prompt.split('Search terms (term | matched ad group | clicks | impressions):\n')[1].split('\n').map((l) => l.split(' | ')[0]);
          const out = terms.map((term) => ({ term, ...(AI[term] || { verdict: 'keep', ad_group: 'Cua cuon', reason: 'fine' }) }));
          return resp(200, JSON.stringify({ candidates: [{ content: { parts: [{ text: JSON.stringify(out) }] } }] }));
        }
        throw new Error('unexpected fetch ' + url);
      },
    },
  };
  vm.createContext(sandbox);
  vm.runInContext(SRC, sandbox);
  // The cap is pinned so the pacing fixtures don't move when the live budget does.
  const base = { TELEGRAM_BOT_TOKEN: 'TEST', TELEGRAM_THREAD_ID: '99', GEMINI_API_KEY: 'KEY', MONTHLY_CAP_INCL_VAT: 5000000 };
  vm.runInContext(`Object.assign(CONFIG, ${JSON.stringify({ ...base, ...cfg })})`, sandbox);
  let error = null;
  try {
    vm.runInContext('main()', sandbox);
  } catch (e) {
    error = e;
  }
  return { sent, text: sent.map((s) => s.text).join('\n'), prompts, negatives, queries, calls, intake, sleeps, error, sandbox };
}

function pasteList(text) {
  const lines = text.split('\n');
  const i = lines.findIndex((l) => l.startsWith('Paste into'));
  if (i < 0) return [];
  const out = [];
  for (let j = i + 1; j < lines.length && lines[j].startsWith('['); j++) out.push(lines[j]);
  return out;
}

const tests = [];
const test = (name, fn) => tests.push([name, fn]);

test('main report: sections, numbers, routing', () => {
  const r = run();
  assert.equal(r.error, null);
  assert.equal(r.sent[0].chat_id, '-1003929442040');
  assert.equal(r.sent[0].message_thread_id, 99);
  assert.ok(r.sent.every((s) => s.text.length <= 4096));
  const t = r.text;
  assert.match(t, /📣 HTP Google Ads · Thu 19\/11/);
  assert.match(t, /Today: 10 clicks · ₫140k · 1 lead\n/);
  assert.match(t, /7 days: 70 clicks · ₫980k · 3 leads · ₫327k\/lead/);
  assert.match(t, /Since tracking went live \(9 days\): ₫1,26tr · 4 leads · ₫315k\/lead/);

  const neg = pasteList(t);
  for (const term of ['cửa cuốn hà nội', 'cho thuê cửa cuốn', 'cách sửa cửa cuốn', 'thợ sửa cửa cuốn tuyển dụng', 'cua cuon ha noi']) {
    assert.ok(neg.includes(`[${term}]`), 'should block ' + term);
  }
  for (const term of ['cửa nhôm', 'cửa nhôm kính chung cư cần thơ', 'cửa cuốn chất lượng cao', 'cửa nhôm xingfa', 'lắp cửa kéo cần thơ', 'sửa cửa cuốn bình thủy', 'cửa cuốn austdoor', 'nhôm kính hoà mỹ', 'cửa kéo sắt cũ']) {
    assert.ok(!neg.includes(`[${term}]`), 'should not block ' + term);
  }
  assert.equal(neg[0], '[cửa cuốn hà nội]', 'most expensive first');
  assert.match(t, /• cửa cuốn hà nội · Cua cuon\/Sua chua · 3 clicks ₫13k · contains "hà nội"/);
  assert.match(t, /cho thuê cửa cuốn · Cua cuon · 1 click ₫6k · AI: rental, not a buyer/);
  // Relevant but expensive with no lead: a person decides, it is never auto-blocked.
  assert.match(t, /• cửa nhôm \(Nhom kinh\): ₫520k, 65 clicks, no lead\. Block it, or check the page and who answered\?/);

  assert.match(t, /\[sửa cửa cuốn bình thủy\] > Sua chua · 1 lead\n/);
  assert.match(t, /\[cửa kéo inox cần thơ\] > Cua keo · matched Nhom kinh; AI: clear install buyer \(no lead yet\)/);
  assert.match(t, /🎯 Build a page \(3\+ leads, the ads → SEO loop\): sửa cửa cuốn ninh kiều \(3 leads\)/);
  assert.match(t, /cửa cuốn austdoor \(Cua cuon\): Do you install Austdoor\?/);

  assert.match(t, /✅ On pace: ₫1,82tr spent, about ₫3,47tr by month end at ₫150k\/day \(cap ₫4,63tr\)\./);
  assert.match(t, /Werich: Hold: 4\/10 leads for a first read, ₫315k\/lead so far\. Losing 25% of impressions to budget\./);
  assert.match(t, /Nhom kinh took 60% of last week's spend/);
  assert.match(t, /🚩 Cua keo: ₫1,6tr since tracking went live and no lead/);
  assert.match(t, /Sua chua has no target cost per lead yet/);
  assert.match(t, /Nhom kinh: ₫588k · 42 clicks · 0 leads/);
  assert.ok(!/Cua keo: ₫0/.test(t), 'no empty ad-group rows');

  assert.match(t, /🚩 \[cửa nhôm kính cần thơ\] \(Nhom kinh\): ₫1,6tr since tracking went live, no lead/);
  assert.match(t, /"sửa cửa cuốn" \(Sua chua\): under review/);
  assert.match(t, /\[cửa nhôm kính cần thơ\] \(Nhom kinh\): Quality Score 3, below average on landing page/);
  assert.ok(!/cửa cuốn cần thơ.*no lead/.test(t), 'keyword with a lead is not flagged');

  assert.match(t, /New search terms today: 2 · AI checked \d+ terms/);
  assert.match(t, /Suggest-only: nothing in the account was changed\./);
  assert.ok(!t.includes('no conversion goals'));
  assert.equal(r.negatives.length, 0);
});

test('where ads land: all on /lp', () => {
  const t = run().text;
  assert.match(t, /🔗 Where ads land now: 2 ads, 1 sitelink\n• All on \/lp pages ✅/);
});

test('where ads land: an ad or sitelink off /lp is named, at every level', () => {
  const fx = fixtures();
  fx.liveAds.push({ campaign: { name: 'Werich' }, adGroup: { name: 'Nhom kinh' }, adGroupAd: { ad: { finalUrls: ['https://hungthanhphat.vn/cua-nhom-kinh-can-tho?utm_source=google'] } } });
  fx.sitelinksCampaign.push({ campaign: { name: 'SUA-CT' }, asset: { sitelinkAsset: { linkText: 'Sửa cửa kéo' }, finalUrls: ['https://hungthanhphat.vn/cua-keo-can-tho'] } });
  fx.sitelinksAccount.push({ asset: { sitelinkAsset: { linkText: 'Công trình' }, finalUrls: ['https://hungthanhphat.vn/cong-trinh/'] } });
  const section = run({ fx }).text.split('🔗 ')[1].split('\n\n')[0].split('\n');
  assert.deepEqual(section, [
    'Where ads land now: 3 ads, 3 sitelinks',
    '• 🚩 Ad · Werich › Nhom kinh → /cua-nhom-kinh-can-tho: point it at its /lp page',
    '• 🚩 Sitelink "Sửa cửa kéo" · SUA-CT (campaign level) → /cua-keo-can-tho: point it at its /lp page',
    '• 🚩 Sitelink "Công trình" · account level → /cong-trinh: point it at its /lp page',
  ]);
});

test('where ads land: query failed, no section rather than a wrong "all on /lp"', () => {
  const r = run({ failQuery: 'ad_group_ad' });
  assert.ok(!r.text.includes('Where ads land'));
  assert.match(r.text, /ad destinations: Unrecognized field/);
});

test('taps by page: call, Zalo and form per page, plus the call button on the ad', () => {
  const r = run();
  const t = r.text;
  const section = t.split('📞 Taps by page, since tracking went live\n')[1].split('\n\n')[0].split('\n');
  assert.deepEqual(section, [
    '• /lp/sua-cua-cuon-can-tho · 15 clicks ₫100k · 2 calls, 1 Zalo',
    '• /lp/cua-keo-can-tho · 5 clicks ₫30k · 1 form',
    '• /lp/cua-nhom-kinh-can-tho · 40 clicks ₫250k · no taps',
    '• /cua-cuon-can-tho · 4 clicks ₫20k · no taps · old page, last click 12/11',
    '• 🚩 /cua-nhom-kinh-can-tho · 2 clicks ₫12k · no taps · old page, last click 16/11: an ad or sitelink still lands here',
    '• Call button on the ad itself (no page visit): 3 taps',
  ]);
  assert.ok(!t.includes('bang-gia-cua-keo'), 'a page with no clicks and no taps is left out');
  const q = (s) => r.queries.find((x) => x.includes(s));
  assert.match(q('metrics.all_conversions FROM landing_page_view'), /BETWEEN '2026-11-11' AND '2026-11-19'/);
  assert.match(q("click_type IN ('CALLS', 'MOBILE_CALL_TRACKING')"), /BETWEEN '2026-11-11' AND '2026-11-19'/);
});

test('taps by page: conversion actions unreadable, no page lines rather than wrong ones', () => {
  const t = run({ failQuery: 'conversion_action' }).text;
  assert.ok(!t.includes('/lp/'), t);
  assert.match(t, /📞 Taps by page, since tracking went live\n• Call button on the ad itself \(no page visit\): 3 taps/);
  assert.match(t, /⚠️ Couldn't read conversion actions/);
});

test('the day traffic breakdown: landing pages and conversion channels', () => {
  const fx = fixtures();
  const yCamp = fx.campaignDays.find((c) => c.segments.date === '2026-11-19');
  yCamp.metrics = { clicks: '24', costMicros: mi(179930), impressions: '100', conversions: 2 };

  fx.pageClicks.push(
    { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/lp/cua-keo-can-tho' }, segments: { date: '2026-11-19' }, metrics: { clicks: '8', costMicros: mi(39772) } },
    { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/lp/cua-cuon-can-tho' }, segments: { date: '2026-11-19' }, metrics: { clicks: '14', costMicros: mi(125158) } },
  );

  fx.pageTaps.push(
    { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/lp/cua-keo-can-tho' }, segments: { conversionActionName: 'Website (web) call_click', date: '2026-11-19' }, metrics: { allConversions: 1 } },
    { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/lp/cua-keo-can-tho' }, segments: { conversionActionName: 'Gọi điện (Ads tag)', date: '2026-11-19' }, metrics: { allConversions: 1 } },
    { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/lp/cua-keo-can-tho' }, segments: { conversionActionName: 'Website (web) zalo_click', date: '2026-11-19' }, metrics: { allConversions: 1 } },
    { landingPageView: { unexpandedFinalUrl: 'https://hungthanhphat.vn/lp/cua-keo-can-tho' }, segments: { conversionActionName: 'Website (web) form_submit', date: '2026-11-15' }, metrics: { allConversions: 0.5 } },
  );

  const t = run({ fx }).text;
  assert.ok(t.includes('Lưu lượng hôm nay:\n'));
  const section = t.split('Lưu lượng hôm nay:\n')[1].split('\n\n')[0].split('\n');
  assert.deepEqual(section, [
    '/lp/cua-keo-can-tho: 8 clicks (₫39.772) ➔ mang về 2 lead (chi phí cực tốt: ~₫20k/lead).',
    '/lp/cua-cuon-can-tho: 14 clicks (₫125.158) ➔ 0 lead.',
    'Các trang / sitelink khác: 2 clicks (₫15.000) ➔ 0 lead.',
    '📞 Calls (Cuộc gọi): 1 tap',
    '💬 Zalo (Nhắn tin Zalo): 1 tap',
    '📝 Webform (Điền form yêu cầu): 0 form (lũy kế form của trang cửa kéo vẫn giữ nguyên ở mức 1.5 forms)',
  ]);
});

test('AI gets only open, unproven, non-rule terms', () => {
  const [p] = run().prompts;
  const list = p.split('impressions):\n')[1];
  assert.ok(list.includes('cửa cuốn austdoor | Cua cuon | 1 | 7'));
  assert.ok(list.includes('cửa nhôm | Nhom kinh | 65 |'), 'same term across days is merged');
  for (const t of ['lắp cửa kéo cần thơ', 'cửa cuốn hà nội', 'sửa cửa cuốn bình thủy', 'cách sửa cửa cuốn', 'cường lực kính cửa', 'nhôm kính hoà mỹ']) {
    assert.ok(!list.split('\n').some((l) => l.startsWith(t + ' |')), 'should not send ' + t);
  }
  assert.ok(list.split('\n').includes('cửa cuốn giá rẻ | Nhom kinh | 1 | 7'), 'ad-group negative only covers its own ad group: ' + list);
  assert.ok(p.includes('Hưng Thành Phát'));
});

test('date windows: 28 days, leads from the GA4 import day', () => {
  const { queries } = run();
  const q = (from) => queries.find((x) => x.includes('FROM ' + from));
  assert.match(q('search_term_view'), /BETWEEN '2026-10-23' AND '2026-11-19'/);
  assert.match(q('keyword_view'), /BETWEEN '2026-11-11' AND '2026-11-19'/);
  assert.match(queries.find((x) => x.includes('search_budget_lost')), /BETWEEN '2026-11-13' AND '2026-11-19'/);
});

test('no Gemini key: phrase list only', () => {
  const r = run({ cfg: { GEMINI_API_KEY: '' } });
  assert.equal(r.prompts.length, 0);
  assert.match(r.text, /AI check off, phrase list only/);
  assert.equal(r.intake.length, 0);
  const neg = pasteList(r.text);
  assert.ok(neg.includes('[cửa cuốn hà nội]'));
  assert.ok(!neg.includes('[cho thuê cửa cuốn]'));
  assert.match(r.text, /🤔 Your call \(1\)\n• cửa nhôm \(Nhom kinh\): ₫520k/);
  assert.ok(!r.text.includes('austdoor'));
});

test('Claude on the subscription: report first, then the open terms go to the VPS', () => {
  const r = run({ cfg: { CLAUDE_INTAKE_TOKEN: 'CT' } });
  assert.equal(r.error, null);
  assert.equal(r.prompts.length, 0, 'Gemini is not called when Claude is set');
  assert.deepEqual(r.calls, ['telegram', 'intake']);
  const { headers, body } = r.intake[0];
  assert.equal(headers.Authorization, 'Bearer CT');
  assert.equal(body.date, '2026-11-19');
  assert.deepEqual(Object.keys(body.spend), ['day', 'd7', 'mtd'], 'account spend rides along for the scorecard');
  assert.ok(Object.values(body.spend).every((v) => Number.isInteger(v) && v >= 0), JSON.stringify(body.spend));
  assert.ok(body.spend.d7 > 0 && body.spend.d7 >= body.spend.day, JSON.stringify(body.spend));
  assert.match(body.business, /Hưng Thành Phát/);
  assert.ok(body.ad_groups['Cua keo']);
  const terms = Object.fromEntries(body.terms.map((t) => [t.term, t]));
  assert.deepEqual(terms['cửa cuốn austdoor'], { term: 'cửa cuốn austdoor', groups: ['Cua cuon'], clicks: 1, imp: 7, cost: 5000 });
  assert.equal(terms['cửa nhôm'].cost, 520000, 'same term across days is merged');
  for (const t of ['lắp cửa kéo cần thơ', 'cửa cuốn hà nội', 'sửa cửa cuốn bình thủy', 'cách sửa cửa cuốn']) {
    assert.ok(!terms[t], 'should not send ' + t);
  }
  assert.match(r.text, /🤖 Claude is checking 8 open search terms; its read follows in a minute/);
  assert.ok(pasteList(r.text).includes('[cửa cuốn hà nội]'), 'rules still run');
  // Keywords and lead terms, so the VPS never offers a block word that would hit one.
  for (const k of ['sửa cửa cuốn', 'cửa nhôm kính cần thơ', 'lắp cửa kéo cần thơ', 'sửa cửa cuốn bình thủy']) {
    assert.ok(body.keywords.includes(k), 'should protect ' + k);
  }
  assert.ok(!body.keywords.includes('cửa cuốn austdoor'));
});

test('keywords unreadable: the VPS is not told there are none', () => {
  const r = run({ cfg: { CLAUDE_INTAKE_TOKEN: 'CT' }, failQuery: 'ad_group_criterion' });
  assert.equal(r.intake[0].body.keywords, undefined);
});

test('Claude intake down: a warning follows the report', () => {
  const r = run({ cfg: { CLAUDE_INTAKE_TOKEN: 'CT' }, intakeCode: 502 });
  assert.equal(r.error, null);
  assert.deepEqual(r.calls, ['telegram', 'intake', 'telegram']);
  assert.match(r.sent[1].text, /⚠️ Couldn't hand today's search terms to Claude: HTTP 502 Bad Gateway\. The report above still stands\./);
});

test('Claude set but nothing open: no hand-off', () => {
  const fx = fixtures();
  fx.termDays = fx.termDays.filter((t) => /hà nội|tuyển dụng/.test(t.searchTermView.searchTerm));
  const r = run({ cfg: { CLAUDE_INTAKE_TOKEN: 'CT' }, fx });
  assert.equal(r.intake.length, 0);
  assert.match(r.text, /No open search terms for Claude to check/);
});

test('Gemini error: report still goes out', () => {
  const r = run({ gemini: '404' });
  assert.equal(r.error, null);
  assert.match(r.text, /⚠️ AI check failed: HTTP 404/);
  assert.ok(pasteList(r.text).includes('[cửa cuốn hà nội]'));
});

test('auto-apply: exact negatives, capped, most expensive first', () => {
  const r = run({ cfg: { APPLY_NEGATIVES: true, MAX_NEGATIVES_PER_RUN: 2 } });
  assert.deepEqual(r.negatives, [{ id: 111, t: '[cửa cuốn hà nội]' }, { id: 111, t: '[cho thuê cửa cuốn]' }]);
  assert.match(r.text, /Added as exact negatives: \[cửa cuốn hà nội\] \[cho thuê cửa cuốn\]/);
  assert.match(r.text, /Auto-apply on: negatives only, max 2\/day/);
});

test('auto-apply in preview says so', () => {
  const r = run({ cfg: { APPLY_NEGATIVES: true, MAX_NEGATIVES_PER_RUN: 1 }, preview: true });
  assert.match(r.text, /Preview run: would add \[cửa cuốn hà nội\]/);
  assert.match(r.text, /Preview run: nothing in the account was changed\./);
});

test('no conversion goals: loud warning', () => {
  const fx = fixtures();
  fx.conversionActions = [];
  assert.match(run({ fx }).text, /⚠️ The account has no conversion goals/);
});

test('a broken query is reported, not fatal', () => {
  const r = run({ failQuery: 'keyword_view' });
  assert.equal(r.error, null);
  assert.match(r.text, /⚠️ Couldn't read keyword stats: Unrecognized field/);
  assert.match(r.text, /🛑 Stop paying for/);
});

test('over the monthly cap: says how far to cut', () => {
  const r = run({ fx: fixtures({ budget: 300000 }) });
  assert.match(r.text, /⚠️ At ₫300k\/day the month ends near ₫5,12tr, over the ₫4,63tr cap \(5tr incl\. VAT\)\. Lower the daily budget to ₫255k\./);
});

test('before tracking went live: hold, no lead-based calls', () => {
  const r = run({ today: '2026-11-10' });
  assert.equal(r.error, null);
  assert.ok(!r.queries.some((q) => q.includes('FROM keyword_view') || q.includes('FROM landing_page_view')));
  assert.ok(!r.text.includes('📞'));
  assert.match(r.text, /Werich: Hold: lead tracking starts 2026-11-11\./);
  assert.ok(!pasteList(r.text).includes('[cửa nhôm xingfa]'));
});

test('Telegram failure fails the run', () => {
  const r = run({ telegramCode: 401 });
  assert.match(String(r.error && r.error.message), /Telegram 401/);
  assert.deepEqual(r.sleeps, [], 'a 4xx is not retried');
});

test('Telegram 502 then 200: retried, report still lands', () => {
  const r = run({ telegramCode: [502, 200] });
  assert.equal(r.error, null);
  assert.deepEqual(r.sleeps, [10000]);
  assert.match(r.text, /📣 HTP Google Ads/);
});

test('Telegram 502 three times: gives up after 2 retries', () => {
  const r = run({ telegramCode: 502 });
  assert.match(String(r.error && r.error.message), /Telegram 502/);
  assert.equal(r.calls.filter((c) => c === 'telegram').length, 6, 'report + crash notice, 3 tries each');
});

test('sitelink queries select every status they filter on', () => {
  const r = run();
  for (const q of r.queries.filter((q) => /FROM (ad_group_asset|campaign_asset)/.test(q))) {
    for (const f of ['campaign.status', 'ad_group.status']) {
      if (q.includes(f + " = 'ENABLED'")) assert.ok(q.split(' FROM ')[0].includes(f), f + ' missing from SELECT: ' + q);
    }
  }
});

test('chunk keeps every message under the limit', () => {
  const { sandbox } = run();
  const long = Array.from({ length: 400 }, (_, i) => 'line ' + i + ' ' + 'x'.repeat(30)).join('\n') + '\n' + 'y'.repeat(9000);
  const parts = sandbox.chunk(long, 3900);
  assert.ok(parts.length > 3);
  assert.ok(parts.every((p) => p.length <= 3900));
  assert.equal(parts.join('').replace(/\n/g, '').length, long.replace(/\n/g, '').length);
});

test('money format', () => {
  const { sandbox } = run();
  assert.equal(sandbox.vnd(4629630), '₫4,63tr');
  assert.equal(sandbox.vnd(5000000), '₫5tr');
  assert.equal(sandbox.vnd(1600000), '₫1,6tr');
  assert.equal(sandbox.vnd(255000), '₫255k');
  assert.equal(sandbox.vnd(400), '₫400');
});

if (process.argv.includes('--show')) {
  console.log(run().text + '\n');
}

let failed = 0;
for (const [name, fn] of tests) {
  try {
    fn();
    console.log('ok   ' + name);
  } catch (e) {
    failed++;
    console.log('FAIL ' + name + '\n     ' + e.message.split('\n').join('\n     '));
  }
}
console.log(`\n${tests.length - failed}/${tests.length} passed`);
process.exit(failed ? 1 : 0);
