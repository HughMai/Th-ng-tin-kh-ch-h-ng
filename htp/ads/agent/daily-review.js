/**
 * HTP Google Ads: daily review agent
 * ==================================
 * Runs inside Google Ads (Tools > Bulk actions > Scripts), once a day.
 * Reads the account, applies the decision gates in htp/ads/SETUP-RUNBOOK.md §6–7,
 * and posts a report to the "📣 Google Ads" topic of the HTP agency Telegram group:
 *
 *   🛑 search terms to stop paying for, with a paste-ready negative list
 *   ⭐ search terms to add as keywords (and 🎯 ones worth their own page)
 *   💰 budget: pace against the monthly cap, scale / hold / pause, ad-group spend share
 *   📞 taps by landing page: call, Zalo and form, each page on its own line
 *   🔧 keywords: spend with no lead, policy review, weak Quality Score parts
 *
 * It changes nothing unless APPLY_NEGATIVES is true. Even then it only adds
 * exact-match campaign negatives (at most MAX_NEGATIVES_PER_RUN a day). It never
 * touches budgets, bids, keywords or ads.
 *
 * Cost: free. Google Ads Scripts are free, and the optional AI check uses the
 * Gemini API free tier. Leave GEMINI_API_KEY blank to use the phrase list only.
 *
 * Setup and rules: htp/ads/agent/README.md. Tests: node htp/ads/agent/test_daily_review.mjs
 */

const CONFIG = {
  // Where the report goes. Paste the secrets in the Google Ads editor; never commit them.
  TELEGRAM_BOT_TOKEN: '', // htp-agency/.env > TELEGRAM_AGENCY_BOT_TOKEN
  TELEGRAM_CHAT_ID: '-1003929442040', // HTP agency group
  TELEGRAM_THREAD_ID: '83', // "📣 Google Ads" topic (htp-agency/telegram.json > topics.ads)

  // AI check on the Claude subscription: the VPS reviews the open search terms and posts
  // "🤖 Claude's read" to the same topic a minute later (htp/ads/agent/vps). Used when set.
  CLAUDE_INTAKE_URL: 'https://ads.187-77-133-39.sslip.io/intake',
  CLAUDE_INTAKE_TOKEN: '', // VPS /opt/ads-review/intake.env > INTAKE_TOKEN

  // Alternative AI check, used only when the Claude one isn't set.
  // Free key: https://aistudio.google.com/apikey (the free tier may train on what's sent).
  GEMINI_API_KEY: '',
  GEMINI_MODEL: 'gemini-flash-latest', // Google keeps this alias on the current Flash model
  AI_MAX_TERMS: 150,

  // Money in ₫ (runbook §7)
  MONTHLY_CAP_INCL_VAT: 6600000, // 15/11: Werich ₫150k + SUA-CT ₫50k a day ≈ ₫6,1tr + 8% VAT
  VAT_RATE: 0.08,
  DEFAULT_TARGET_CPL: 500000, // install target cost per lead
  TARGET_CPL_BY_AD_GROUP: {
    'Sua chua': null, // no repair target yet: needs Dad's ticket size, margin and close rate
  },
  CONVERSIONS_LIVE_FROM: '2026-11-11', // GA4 import day. Lead rules ignore spend before it.
  LP_LIVE_FROM: '2026-11-13', // first full day every ad and sitelink landed on /lp (switched the evening of 12/11)

  // Rules
  LOOKBACK_DAYS: 28,
  LEADS_FOR_A_READ: 10,
  LIMITED_BY_BUDGET_LOST_IS: 0.1, // over 10% of impressions lost to budget = "limited by budget"
  AD_GROUP_SHARE_ALERT: 0.5,
  AD_GROUP_SHARE_MIN_SPEND: 100000,
  QUALITY_SCORE_ALERT: 3,

  // Auto-apply. false = suggest only.
  APPLY_NEGATIVES: false,
  MAX_NEGATIVES_PER_RUN: 10,

  MAX_ITEMS_PER_SECTION: 10,

  // Phrases that mean "not a buyer". Matched as whole words, with or without accents.
  // Keep phrases at least two syllables where a short one could hide inside a real word
  // ("cũ" would also catch "chung cư"; "lương" would catch "chất lượng").
  BLOCK_PHRASES: [
    // jobs
    'tuyển dụng', 'tuyển thợ', 'việc làm', 'học nghề', 'học việc', 'lương thợ',
    // DIY, how-to, research
    'tự làm', 'tự lắp', 'tự sửa', 'cách làm', 'cách lắp', 'cách sửa', 'cách tháo', 'cách chỉnh',
    'hướng dẫn', 'là gì', 'video', 'youtube', 'clip',
    // design files
    'bản vẽ', 'autocad', 'cad', 'revit', 'sketchup',
    // second-hand and trade
    'cuốn cũ', 'kéo cũ', 'kính cũ', 'nhôm cũ', 'sắt cũ', 'đồ cũ', 'hàng cũ',
    'thanh lý', 'pass lại', 'thu mua', 'bán sỉ', 'xuất khẩu', 'nhà máy sản xuất',
    // outside the Mekong Delta
    'hà nội', 'hn', 'hồ chí minh', 'hcm', 'tphcm', 'sài gòn', 'thủ đức', 'đà nẵng',
    'bình dương', 'đồng nai', 'biên hòa', 'hải phòng', 'vũng tàu', 'nha trang', 'đà lạt', 'huế',
    // other products and meanings
    'cửa gỗ', 'cửa nhựa', 'chống cháy', 'lưới chống muỗi', 'chả giò', 'bánh cuốn', 'gỏi cuốn',
    // competitors seen in search terms
    'thanh bình', 'hòa mỹ',
  ],

  // Context for the AI check
  BUSINESS:
    'Hưng Thành Phát (HTP) has made, installed and repaired doors in Cần Thơ, Vietnam, since 2005: ' +
    'cửa cuốn (roller shutters), cửa kéo (sliding/folding gates) and cửa nhôm kính ' +
    '(aluminium-glass doors and windows, including Xingfa-profile aluminium, nhôm Xingfa). It also sells their accessories: motors, remotes, ' +
    'bình lưu điện backup batteries, locks. Service area: Cần Thơ and the Mekong Delta (miền Tây). ' +
    'Buyers are homeowners, shops and builders. It also supplies dealers (đại lý). ' +
    'It does not sell second-hand doors, DIY kits or design files, and it does not hire through ads.',
  AD_GROUPS: {
    'Sua chua': 'repairs of existing doors',
    'Cua cuon': 'new roller shutters (cửa cuốn)',
    'Cua keo': 'new sliding/folding gates (cửa kéo)',
    'Nhom kinh': 'new aluminium-glass doors and windows (nhôm kính)',
  },
};

const VERDICTS = ['keep', 'block', 'promote', 'unsure'];

function main() {
  try {
    const tz = AdsApp.currentAccount().getTimeZone();
    const d = buildDates(Utilities.formatDate(new Date(), tz, 'yyyy-MM-dd'), CONFIG);
    const data = fetchData(d);
    const terms = aggregateTerms(data.termDays, d);
    markCovered(terms, data);
    const candidates = aiCandidates(terms, CONFIG);
    const useClaude = !!(CONFIG.CLAUDE_INTAKE_URL && CONFIG.CLAUDE_INTAKE_TOKEN);
    const ai = useClaude ? { claude: true, judged: candidates.length, verdicts: {} } : aiJudge(candidates, CONFIG);
    const review = analyse(data, terms, ai, d, CONFIG);
    review.applied = applyNegatives(review.blocks, CONFIG);
    const text = formatReport(review, d, CONFIG);
    Logger.log(text);
    sendTelegram(text, CONFIG);
    if (useClaude && candidates.length) {
      const err = sendToClaude(candidates, keywordTexts(data, terms), d, CONFIG, review.totals);
      if (err) sendTelegram("⚠️ Couldn't hand today's search terms to Claude: " + err + '. The report above still stands.', CONFIG);
    }
  } catch (e) {
    const msg = '❌ HTP Google Ads daily review crashed: ' + (e && e.message ? e.message : e);
    Logger.log(msg);
    try {
      sendTelegram(msg, CONFIG);
    } catch (ignored) {
      // The log above still has it.
    }
    throw e;
  }
}

// ---------------------------------------------------------------- dates

function buildDates(today, cfg) {
  const end = today; // runs 20:00–21:00, after the ads stop at 19:00 (Google's stats can lag ~3 h)
  const start28 = addDays(end, -(cfg.LOOKBACK_DAYS - 1));
  const start7 = addDays(end, -6);
  const monthStart = end.slice(0, 8) + '01';
  const y = Number(end.slice(0, 4));
  const m = Number(end.slice(5, 7));
  const daysInMonth = new Date(Date.UTC(y, m, 0)).getUTCDate();
  const daysElapsed = Number(end.slice(8, 10));
  const leadStart = cfg.CONVERSIONS_LIVE_FROM > start28 ? cfg.CONVERSIONS_LIVE_FROM : start28;
  return {
    today: today,
    end: end,
    start7: start7,
    start28: start28,
    monthStart: monthStart,
    daysInMonth: daysInMonth,
    daysElapsed: daysElapsed,
    daysLeft: daysInMonth - daysElapsed,
    leadStart: leadStart,
    leadDays: leadStart > end ? 0 : daysBetween(leadStart, end) + 1,
    fetchStart: monthStart < start28 ? monthStart : start28,
  };
}

function addDays(ymd, n) {
  const t = new Date(ymd + 'T00:00:00Z');
  t.setUTCDate(t.getUTCDate() + n);
  return t.toISOString().slice(0, 10);
}

function daysBetween(a, b) {
  return Math.round((Date.parse(b + 'T00:00:00Z') - Date.parse(a + 'T00:00:00Z')) / 864e5);
}

// ---------------------------------------------------------------- read the account

function fetchData(d) {
  const errors = [];
  const q = function (name, gaql) {
    const rows = [];
    try {
      const it = AdsApp.search(gaql);
      while (it.hasNext()) rows.push(it.next());
    } catch (e) {
      errors.push(name + ': ' + (e && e.message ? e.message : e));
    }
    return rows;
  };
  const between = function (a, b) {
    return "segments.date BETWEEN '" + a + "' AND '" + b + "'";
  };

  return {
    errors: errors,
    campaignDays: q(
      'campaigns',
      'SELECT campaign.id, campaign.name, campaign.status, campaign_budget.amount_micros, segments.date, ' +
        'metrics.cost_micros, metrics.clicks, metrics.impressions, metrics.conversions ' +
        "FROM campaign WHERE campaign.status != 'REMOVED' AND " + between(d.fetchStart, d.end)
    ),
    campaignShare: q(
      'impression share',
      'SELECT campaign.id, metrics.search_budget_lost_impression_share ' +
        "FROM campaign WHERE campaign.status = 'ENABLED' AND " + between(d.start7, d.end)
    ),
    adGroupDays: q(
      'ad groups',
      'SELECT campaign.name, ad_group.name, segments.date, ' +
        'metrics.cost_micros, metrics.clicks, metrics.impressions, metrics.conversions ' +
        "FROM ad_group WHERE ad_group.status != 'REMOVED' AND " + between(d.start28, d.end)
    ),
    keywords: q(
      'keywords',
      'SELECT ad_group.name, ad_group_criterion.criterion_id, ad_group_criterion.keyword.text, ' +
        'ad_group_criterion.keyword.match_type, ad_group_criterion.approval_status, ' +
        'ad_group_criterion.quality_info.quality_score, ad_group_criterion.quality_info.creative_quality_score, ' +
        'ad_group_criterion.quality_info.post_click_quality_score, ad_group_criterion.quality_info.search_predicted_ctr ' +
        "FROM ad_group_criterion WHERE ad_group_criterion.type = 'KEYWORD' AND ad_group_criterion.negative = FALSE " +
        "AND ad_group_criterion.status = 'ENABLED' AND ad_group.status = 'ENABLED' AND campaign.status = 'ENABLED'"
    ),
    keywordStats:
      d.leadDays > 0
        ? q(
            'keyword stats',
            'SELECT ad_group.name, ad_group_criterion.criterion_id, ad_group_criterion.keyword.text, ' +
              'ad_group_criterion.keyword.match_type, metrics.cost_micros, metrics.clicks, metrics.conversions ' +
              "FROM keyword_view WHERE ad_group_criterion.status = 'ENABLED' AND " + between(d.leadStart, d.end)
          )
        : [],
    termDays: q(
      'search terms',
      'SELECT search_term_view.search_term, search_term_view.status, campaign.id, campaign.name, ad_group.name, ' +
        'segments.date, metrics.impressions, metrics.clicks, metrics.cost_micros, metrics.conversions ' +
        'FROM search_term_view WHERE ' + between(d.start28, d.end)
    ),
    conversionActions: q(
      'conversion actions',
      'SELECT conversion_action.name, conversion_action.type, conversion_action.primary_for_goal ' +
        "FROM conversion_action WHERE conversion_action.status = 'ENABLED'"
    ),
    // Taps by landing page. Conversion segments can't sit next to clicks and cost, hence two
    // queries. all_conversions, so a tap still counts after it is made Secondary (runbook §7).
    pageClicks:
      d.leadDays > 0
        ? q(
            'landing pages',
            'SELECT landing_page_view.unexpanded_final_url, segments.date, metrics.clicks, metrics.cost_micros ' +
              'FROM landing_page_view WHERE ' + between(d.leadStart, d.end)
          )
        : [],
    pageTaps:
      d.leadDays > 0
        ? q(
            'landing page taps',
            'SELECT landing_page_view.unexpanded_final_url, segments.conversion_action_name, segments.date, metrics.all_conversions ' +
              'FROM landing_page_view WHERE metrics.all_conversions > 0 AND ' + between(d.leadStart, d.end)
          )
        : [],
    adCalls:
      d.leadDays > 0
        ? q(
            'ad call taps',
            'SELECT campaign.id, segments.click_type, segments.date, metrics.clicks ' +
              "FROM campaign WHERE segments.click_type IN ('CALLS', 'MOBILE_CALL_TRACKING') AND " + between(d.leadStart, d.end)
          )
        : [],
    // Where every serving ad and sitelink lands today, read from the account, not from the CSVs.
    liveAds: q(
      'ad destinations',
      'SELECT campaign.name, ad_group.name, ad_group_ad.ad.final_urls FROM ad_group_ad ' +
        "WHERE ad_group_ad.status = 'ENABLED' AND ad_group.status = 'ENABLED' AND campaign.status = 'ENABLED'"
    ),
    sitelinksAdGroup: q(
      'sitelink destinations',
      // Google rejects a WHERE on campaign/ad_group status unless the field is also selected.
      'SELECT campaign.name, campaign.status, ad_group.name, ad_group.status, asset.sitelink_asset.link_text, asset.final_urls FROM ad_group_asset ' +
        "WHERE ad_group_asset.field_type = 'SITELINK' AND ad_group_asset.status = 'ENABLED' " +
        "AND ad_group.status = 'ENABLED' AND campaign.status = 'ENABLED'"
    ),
    sitelinksCampaign: q(
      'sitelink destinations',
      'SELECT campaign.name, campaign.status, asset.sitelink_asset.link_text, asset.final_urls FROM campaign_asset ' +
        "WHERE campaign_asset.field_type = 'SITELINK' AND campaign_asset.status = 'ENABLED' AND campaign.status = 'ENABLED'"
    ),
    sitelinksAccount: q(
      'sitelink destinations',
      'SELECT asset.sitelink_asset.link_text, asset.final_urls FROM customer_asset ' +
        "WHERE customer_asset.field_type = 'SITELINK' AND customer_asset.status = 'ENABLED'"
    ),
    // Existing negatives, so terms they already block aren't suggested again.
    negCampaign: q(
      'campaign negatives',
      'SELECT campaign.id, campaign_criterion.keyword.text, campaign_criterion.keyword.match_type ' +
        "FROM campaign_criterion WHERE campaign_criterion.negative = TRUE AND campaign_criterion.type = 'KEYWORD' " +
        "AND campaign.status != 'REMOVED'"
    ),
    negAdGroup: q(
      'ad group negatives',
      'SELECT campaign.id, ad_group.name, ad_group_criterion.keyword.text, ad_group_criterion.keyword.match_type ' +
        "FROM ad_group_criterion WHERE ad_group_criterion.negative = TRUE AND ad_group_criterion.type = 'KEYWORD' " +
        "AND ad_group.status != 'REMOVED'"
    ),
    negShared: q(
      'negative lists',
      'SELECT shared_set.id, shared_criterion.keyword.text, shared_criterion.keyword.match_type ' +
        "FROM shared_criterion WHERE shared_set.type = 'NEGATIVE_KEYWORDS' AND shared_set.status = 'ENABLED'"
    ),
    negSharedLinks: q(
      'negative list links',
      'SELECT campaign.id, shared_set.id FROM campaign_shared_set ' +
        "WHERE shared_set.type = 'NEGATIVE_KEYWORDS' AND campaign_shared_set.status = 'ENABLED'"
    ),
  };
}

// Mark the terms an existing negative already blocks. Google applies negatives literally
// (no close variants), so this matches exact / phrase / broad on whole words, no accent folding.
function markCovered(terms, data) {
  const neg = function (text, matchType) {
    return { words: norm(text).split(' ').filter(Boolean), match: matchType };
  };
  const byCampaign = {};
  const byGroup = {};
  const push = function (map, key, n) {
    (map[key] = map[key] || []).push(n);
  };
  data.negCampaign.forEach(function (row) {
    push(byCampaign, String(g(row, 'campaign.id')), neg(g(row, 'campaignCriterion.keyword.text'), g(row, 'campaignCriterion.keyword.matchType')));
  });
  data.negAdGroup.forEach(function (row) {
    push(byGroup, String(g(row, 'campaign.id')) + '|' + g(row, 'adGroup.name'), neg(g(row, 'adGroupCriterion.keyword.text'), g(row, 'adGroupCriterion.keyword.matchType')));
  });
  const bySet = {};
  data.negShared.forEach(function (row) {
    push(bySet, String(g(row, 'sharedSet.id')), neg(g(row, 'sharedCriterion.keyword.text'), g(row, 'sharedCriterion.keyword.matchType')));
  });
  data.negSharedLinks.forEach(function (row) {
    (bySet[String(g(row, 'sharedSet.id'))] || []).forEach(function (n) {
      push(byCampaign, String(g(row, 'campaign.id')), n);
    });
  });
  terms.forEach(function (t) {
    const w = t.term.split(' ');
    const list = (byCampaign[t.campaignId] || []).concat(byGroup[t.campaignId + '|' + t.adGroup] || []);
    t.covered = list.some(function (n) {
      return negBlocks(n, w);
    });
  });
}

function negBlocks(n, w) {
  if (!n.words.length) return false;
  if (n.match === 'EXACT') return n.words.join(' ') === w.join(' ');
  if (n.match === 'PHRASE') return (' ' + w.join(' ') + ' ').indexOf(' ' + n.words.join(' ') + ' ') >= 0;
  return n.words.every(function (x) {
    return w.indexOf(x) >= 0;
  });
}

function aggregateTerms(rows, d) {
  const map = {};
  rows.forEach(function (row) {
    const raw = g(row, 'searchTermView.searchTerm');
    if (!raw) return;
    const term = norm(raw);
    const group = g(row, 'adGroup.name') || '';
    const key = term + '|' + group;
    const date = g(row, 'segments.date');
    const m = metrics(row);
    let t = map[key];
    if (!t) {
      t = map[key] = {
        term: term,
        status: g(row, 'searchTermView.status') || 'NONE',
        campaignId: String(g(row, 'campaign.id')),
        adGroup: group,
        imp: 0,
        clicks: 0,
        cost: 0,
        leadCost: 0,
        leadConv: 0,
        firstSeen: date,
      };
    }
    t.imp += m.imp;
    t.clicks += m.clicks;
    t.cost += m.cost;
    if (d.leadDays > 0 && date >= d.leadStart) {
      t.leadCost += m.cost;
      t.leadConv += m.conv;
    }
    if (date < t.firstSeen) t.firstSeen = date;
  });
  return Object.keys(map).map(function (k) {
    return map[k];
  });
}

function isCandidate(t) {
  return !t.covered && ['ADDED', 'EXCLUDED', 'ADDED_EXCLUDED'].indexOf(t.status) < 0;
}

// ---------------------------------------------------------------- AI check (optional)

// Open search terms the rules can't settle: not a keyword or negative yet, no lead, no
// phrase-list hit. One entry per term, most expensive first.
function aiCandidates(terms, cfg) {
  const seen = {};
  const list = [];
  terms
    .filter(function (t) {
      return isCandidate(t) && t.leadConv === 0 && t.term.length <= 200 && !blockPhrase(t.term, cfg.BLOCK_PHRASES);
    })
    .sort(function (a, b) {
      return b.cost - a.cost || b.imp - a.imp;
    })
    .forEach(function (t) {
      if (seen[t.term]) {
        seen[t.term].groups.push(t.adGroup);
        seen[t.term].clicks += t.clicks;
        seen[t.term].imp += t.imp;
        seen[t.term].cost += t.cost;
      } else if (list.length < cfg.AI_MAX_TERMS) {
        seen[t.term] = { term: t.term, groups: [t.adGroup], clicks: t.clicks, imp: t.imp, cost: t.cost };
        list.push(seen[t.term]);
      }
    });
  return list;
}

// Keyword texts and terms that brought a lead. The VPS never suggests a block word that hides
// inside one, nor calls a word "in no keyword yet" when one has it. Null if keywords couldn't be read.
function keywordTexts(data, terms) {
  if (data.errors.some(function (e) { return e.indexOf('keywords:') === 0; })) return null;
  const out = {};
  data.keywords.forEach(function (row) {
    out[norm(g(row, 'adGroupCriterion.keyword.text'))] = true;
  });
  terms.forEach(function (t) {
    if (t.leadConv > 0) out[t.term] = true;
  });
  return Object.keys(out);
}

// Hand the open terms to the VPS, which asks Claude and posts its own message.
// Returns null on success, or what went wrong.
function sendToClaude(list, keywords, d, cfg, totals) {
  try {
    const res = UrlFetchApp.fetch(cfg.CLAUDE_INTAKE_URL, {
      method: 'post',
      contentType: 'application/json',
      headers: { Authorization: 'Bearer ' + cfg.CLAUDE_INTAKE_TOKEN },
      payload: JSON.stringify({
        date: d.end,
        business: cfg.BUSINESS,
        ad_groups: cfg.AD_GROUPS,
        keywords: keywords || undefined,
        // Account spend before VAT, for the Monday scorecard (agents/scorecard): the open terms alone undercount it.
        spend: totals ? { day: Math.round(totals.y.cost), d7: Math.round(totals.w.cost), mtd: Math.round(totals.m.cost) } : undefined,
        terms: list.map(function (t) {
          return { term: t.term, groups: t.groups, clicks: t.clicks, imp: t.imp, cost: Math.round(t.cost) };
        }),
      }),
      muteHttpExceptions: true,
    });
    const code = res.getResponseCode();
    return code === 200 || code === 202 ? null : 'HTTP ' + code + ' ' + res.getContentText().slice(0, 120);
  } catch (e) {
    return String(e && e.message ? e.message : e).slice(0, 160);
  }
}

function aiJudge(list, cfg) {
  if (!cfg.GEMINI_API_KEY) return { off: true, verdicts: {} };
  if (!list.length) return { verdicts: {}, judged: 0 };

  const groups = Object.keys(cfg.AD_GROUPS)
    .map(function (k) {
      return '- ' + k + ': ' + cfg.AD_GROUPS[k];
    })
    .join('\n');
  const lines = list
    .map(function (t) {
      return t.term + ' | ' + t.groups.join('/') + ' | ' + t.clicks + ' | ' + t.imp;
    })
    .join('\n');
  const prompt =
    'You review Google Ads search terms for a local business and decide, for each one, whether it should keep paying for it.\n\n' +
    'Business: ' + cfg.BUSINESS + '\n\n' +
    'Ad groups:\n' + groups + '\n\n' +
    'Verdicts:\n' +
    '- "block": this searcher cannot become a customer (jobs, DIY or how-to, second-hand, outside the service area, ' +
    "a product the business doesn't sell, a competitor's own name, an unrelated meaning).\n" +
    '- "promote": a clear buyer, specific enough to add as an exact-match keyword. Set "ad_group" to the ad group it ' +
    'belongs in, which may differ from the one it matched.\n' +
    '- "unsure": the owner must decide (for example a door brand they may or may not install, or a dealer enquiry). ' +
    'Put the question to ask in "reason".\n' +
    '- "keep": fine as it is.\n' +
    'Most terms should be "keep". Only use "block" when you are confident.\n\n' +
    'Return a JSON array with one object per term:\n' +
    '[{"term": "<the term exactly as given>", "verdict": "keep|block|promote|unsure", "ad_group": "<ad group name>", ' +
    '"reason": "<at most 10 words, English>"}]\n\n' +
    'Search terms (term | matched ad group | clicks | impressions):\n' + lines;

  let res;
  try {
    res = UrlFetchApp.fetch(
      'https://generativelanguage.googleapis.com/v1beta/models/' + cfg.GEMINI_MODEL + ':generateContent',
      {
        method: 'post',
        contentType: 'application/json',
        headers: { 'x-goog-api-key': cfg.GEMINI_API_KEY },
        payload: JSON.stringify({
          contents: [{ role: 'user', parts: [{ text: prompt }] }],
          generationConfig: { responseMimeType: 'application/json', temperature: 0 },
        }),
        muteHttpExceptions: true,
      }
    );
  } catch (e) {
    return { error: String(e && e.message ? e.message : e).slice(0, 160), verdicts: {} };
  }
  if (res.getResponseCode() !== 200) {
    return { error: 'HTTP ' + res.getResponseCode() + ': ' + res.getContentText().slice(0, 160), verdicts: {} };
  }
  try {
    const body = JSON.parse(res.getContentText());
    const text = body.candidates[0].content.parts
      .filter(function (p) {
        return !p.thought;
      })
      .map(function (p) {
        return p.text || '';
      })
      .join('');
    let arr = JSON.parse(text);
    if (!Array.isArray(arr)) arr = arr.terms || arr.items || arr.results || [];
    const verdicts = {};
    arr.forEach(function (v) {
      if (!v || typeof v.term !== 'string' || VERDICTS.indexOf(v.verdict) < 0) return;
      verdicts[norm(v.term)] = {
        verdict: v.verdict,
        adGroup: Object.prototype.hasOwnProperty.call(cfg.AD_GROUPS, v.ad_group) ? v.ad_group : null,
        reason: String(v.reason || '').slice(0, 90),
      };
    });
    return { verdicts: verdicts, judged: list.length };
  } catch (e) {
    return { error: 'unreadable reply (' + (e && e.message ? e.message : e) + ')', verdicts: {} };
  }
}

// ---------------------------------------------------------------- the rules

function analyse(data, terms, ai, d, cfg) {
  const r = {
    errors: data.errors.slice(),
    ai: ai,
    totals: { y: zero(), w: zero(), m: zero(), lead: zero() },
    blocks: [],
    promotes: [],
    pages: [],
    unsure: [],
    budget: [],
    adGroups: [],
    taps: { pages: [], adCalls: 0 },
    landing: { ads: 0, sitelinks: 0, off: [], failed: false },
    keywordNotes: [],
    newYesterday: 0,
    noConversionGoals: false,
  };
  const inLead = function (date) {
    return d.leadDays > 0 && date >= d.leadStart && date <= d.end;
  };
  const targetFor = function (group) {
    return Object.prototype.hasOwnProperty.call(cfg.TARGET_CPL_BY_AD_GROUP, group)
      ? cfg.TARGET_CPL_BY_AD_GROUP[group]
      : cfg.DEFAULT_TARGET_CPL;
  };
  const N = cfg.LEADS_FOR_A_READ;

  // Conversion goals: without them every rule below is blind.
  const convFailed = r.errors.some(function (e) {
    return e.indexOf('conversion actions') === 0;
  });
  const primary = data.conversionActions.filter(function (row) {
    return g(row, 'conversionAction.primaryForGoal') !== false;
  });
  r.noConversionGoals = !convFailed && primary.length === 0;

  // Campaigns and account totals
  const camps = {};
  data.campaignDays.forEach(function (row) {
    const date = g(row, 'segments.date');
    const m = metrics(row);
    const id = String(g(row, 'campaign.id'));
    let c = camps[id];
    if (!c) c = camps[id] = { id: id, name: g(row, 'campaign.name'), status: '', budget: 0, budgetDate: '', lead: zero() };
    if (date >= c.budgetDate) {
      c.budget = micros(g(row, 'campaignBudget.amountMicros'));
      c.status = g(row, 'campaign.status');
      c.budgetDate = date;
    }
    if (date === d.end) add(r.totals.y, m);
    if (date >= d.start7) add(r.totals.w, m);
    if (date >= d.monthStart) add(r.totals.m, m);
    if (inLead(date)) {
      add(r.totals.lead, m);
      add(c.lead, m);
    }
  });
  const lostIS = {};
  data.campaignShare.forEach(function (row) {
    lostIS[String(g(row, 'campaign.id'))] = Number(g(row, 'metrics.searchBudgetLostImpressionShare') || 0);
  });

  // Pace against the monthly cap
  const cap = cfg.MONTHLY_CAP_INCL_VAT / (1 + cfg.VAT_RATE);
  let dailyBudget = 0;
  Object.keys(camps).forEach(function (id) {
    if (camps[id].status === 'ENABLED') dailyBudget += camps[id].budget;
  });
  const mtd = r.totals.m.cost;
  const projected = mtd + dailyBudget * d.daysLeft;
  r.pace = { cap: cap, mtd: mtd, projected: projected, dailyBudget: dailyBudget };
  if (d.daysLeft === 0) {
    r.budget.push('Month closed: ' + vnd(mtd) + ' of the ' + vnd(cap) + ' ad-spend cap.');
  } else if (mtd >= cap) {
    r.budget.push('⚠️ The ' + vnd(cap) + ' monthly cap is already spent (' + vnd(mtd) + '). Pause, or agree the overspend with Dad.');
  } else if (projected > cap * 1.02) {
    const maxDaily = Math.floor((cap - mtd) / d.daysLeft / 1000) * 1000;
    r.budget.push(
      '⚠️ At ' + vnd(dailyBudget) + '/day the month ends near ' + vnd(projected) + ', over the ' + vnd(cap) +
        ' cap (' + vnd(cfg.MONTHLY_CAP_INCL_VAT).replace('₫', '') + ' incl. VAT). Lower the daily budget to ' + vnd(maxDaily) + '.'
    );
  } else {
    r.budget.push(
      '✅ On pace: ' + vnd(mtd) + ' spent, about ' + vnd(projected) + ' by month end at ' + vnd(dailyBudget) +
        '/day (cap ' + vnd(cap) + ').'
    );
  }

  // Scale / hold / pause per campaign (runbook §7)
  Object.keys(camps).forEach(function (id) {
    const c = camps[id];
    if (c.status !== 'ENABLED' && c.lead.cost === 0) return;
    const t = cfg.DEFAULT_TARGET_CPL;
    const leads = c.lead.conv;
    const spend = c.lead.cost;
    const cpl = leads > 0 ? spend / leads : null;
    const lost = lostIS[id] || 0;
    let v;
    if (d.leadDays === 0) {
      v = 'Hold: lead tracking starts ' + cfg.CONVERSIONS_LIVE_FROM + '.';
    } else if (leads >= N && cpl <= t && lost > cfg.LIMITED_BY_BUDGET_LOST_IS) {
      v =
        'Scale +20–30%: ' + vnd(cpl) + '/lead on ' + num(leads) + ' leads and ' + pct(lost) +
        ' of impressions lost to budget. Only if every paid lead was answered on time, and 2+ weeks since the last raise.';
    } else if (leads >= N && cpl > 2 * t) {
      v = 'Pause: ' + vnd(cpl) + '/lead is over 2× the ' + vnd(t) + ' target.';
    } else if (spend >= 5 * t && leads < 2) {
      v = 'Pause: ' + vnd(spend) + ' (5× target) for ' + plural(leads, 'lead') + '.';
    } else if (leads >= N) {
      v =
        'Hold: ' + vnd(cpl) + '/lead on ' + num(leads) + ' leads (target ' + vnd(t) + ')' +
        (cpl <= t ? ". Not limited by budget, so more money won't buy more." : '. Fix the page or ad, not the bid.');
    } else {
      v = 'Hold: ' + num(leads) + '/' + N + ' leads for a first read' + (cpl ? ', ' + vnd(cpl) + '/lead so far.' : '.');
    }
    if (lost > cfg.LIMITED_BY_BUDGET_LOST_IS && v.indexOf('Scale') !== 0) {
      v += ' Losing ' + pct(lost) + ' of impressions to budget.';
    }
    r.budget.push(c.name + ': ' + v);
  });

  // Ad groups
  const groups = {};
  data.adGroupDays.forEach(function (row) {
    const date = g(row, 'segments.date');
    const name = g(row, 'adGroup.name');
    const key = g(row, 'campaign.name') + '|' + name;
    const m = metrics(row);
    let gr = groups[key];
    if (!gr) gr = groups[key] = { name: name, w: zero(), lead: zero() };
    if (date >= d.start7) add(gr.w, m);
    if (inLead(date)) add(gr.lead, m);
  });
  const glist = Object.keys(groups)
    .map(function (k) {
      return groups[k];
    })
    .sort(function (a, b) {
      return b.w.cost - a.w.cost;
    });
  const total7 = glist.reduce(function (s, gr) {
    return s + gr.w.cost;
  }, 0);
  const noTarget = [];
  glist.forEach(function (gr) {
    if (gr.w.cost > 0 || gr.w.clicks > 0) {
      r.adGroups.push(gr.name + ': ' + vnd(gr.w.cost) + ' · ' + plural(gr.w.clicks, 'click') + ' · ' + plural(gr.w.conv, 'lead'));
    }
    if (total7 >= cfg.AD_GROUP_SHARE_MIN_SPEND && gr.w.cost / total7 > cfg.AD_GROUP_SHARE_ALERT) {
      r.budget.push(
        gr.name + ' took ' + pct(gr.w.cost / total7) +
          " of last week's spend. If that holds, give it its own campaign and budget cap."
      );
    }
    const t = targetFor(gr.name);
    if (t === null) {
      if (gr.lead.cost > 0) noTarget.push(gr.name);
    } else if (gr.lead.cost >= 3 * t && gr.lead.conv === 0) {
      r.budget.push(
        '🚩 ' + gr.name + ': ' + vnd(gr.lead.cost) + ' since tracking went live and no lead (3× target). ' +
          'Check search terms, the page and who answered before pausing.'
      );
    }
  });
  if (noTarget.length) {
    r.budget.push(noTarget.join(', ') + " has no target cost per lead yet (needs Dad's repair ticket, margin and close rate).");
  }

  // Taps by landing page. A tap counts for the page the ad click landed on. Only website
  // actions count: Google also credits Maps "Local actions" and call-from-ad actions to the
  // ad's page, but those taps never happened on the page.
  const siteActions = {};
  data.conversionActions.forEach(function (row) {
    if (['WEBPAGE', 'WEBPAGE_CODELESS', 'GOOGLE_ANALYTICS_4_CUSTOM'].indexOf(g(row, 'conversionAction.type')) >= 0) {
      siteActions[g(row, 'conversionAction.name')] = true;
    }
  });
  const pages = {};
  const page = function (url) {
    const p = pagePath(url);
    return pages[p] || (pages[p] = {
      path: p,
      clicks: 0,
      cost: 0,
      byAction: {},
      taps: {},
      yClicks: 0,
      yCost: 0,
      yByAction: {},
      yTaps: {},
    });
  };
  data.pageClicks.forEach(function (row) {
    const p = page(g(row, 'landingPageView.unexpandedFinalUrl'));
    const clicks = Number(g(row, 'metrics.clicks') || 0);
    const cost = micros(g(row, 'metrics.costMicros'));
    const date = g(row, 'segments.date') || '';
    p.clicks += clicks;
    p.cost += cost;
    if (clicks > 0 && date > (p.lastClick || '')) p.lastClick = date;
    if (date === d.end) {
      p.yClicks += clicks;
      p.yCost += cost;
    }
  });
  data.pageTaps.forEach(function (row) {
    const name = g(row, 'segments.conversionActionName') || '';
    if (!siteActions[name]) return; // conversion actions unreadable: no page taps rather than wrong ones
    const p = page(g(row, 'landingPageView.unexpandedFinalUrl'));
    const conv = Number(g(row, 'metrics.allConversions') || 0);
    p.byAction[name] = (p.byAction[name] || 0) + conv;
    const date = g(row, 'segments.date') || '';
    if (date === d.end) {
      p.yByAction[name] = (p.yByAction[name] || 0) + conv;
    }
  });
  r.taps.pages = Object.keys(pages)
    .map(function (k) {
      const p = pages[k];
      // The GA4 import and a native Ads tag count the same tap, so take the larger, never the sum.
      Object.keys(p.byAction).forEach(function (name) {
        const kind = tapKind(name);
        p.taps[kind] = Math.max(p.taps[kind] || 0, p.byAction[name]);
      });
      p.total = Object.keys(p.taps).reduce(function (s, kind) {
        return s + p.taps[kind];
      }, 0);
      Object.keys(p.yByAction).forEach(function (name) {
        const kind = tapKind(name);
        p.yTaps[kind] = Math.max(p.yTaps[kind] || 0, p.yByAction[name]);
      });
      p.yTotal = Object.keys(p.yTaps).reduce(function (s, kind) {
        return s + p.yTaps[kind];
      }, 0);
      return p;
    })
    .filter(function (p) {
      return !convFailed && (p.clicks > 0 || p.total > 0);
    })
    .sort(function (a, b) {
      return b.total - a.total || b.clicks - a.clicks;
    });

  let yAdCalls = 0;
  data.adCalls.forEach(function (row) {
    const clicks = Number(g(row, 'metrics.clicks') || 0);
    r.taps.adCalls += clicks;
    if (g(row, 'segments.date') === d.end) yAdCalls += clicks;
  });

  // The day's traffic breakdown by landing page & action channel
  if (!convFailed && d.leadDays > 0) {
    const yPages = Object.keys(pages)
      .map(function (k) {
        return pages[k];
      })
      .filter(function (p) {
        return (p.yClicks || 0) > 0 || (p.yTotal || 0) > 0;
      })
      .sort(function (a, b) {
        return (b.yTotal || 0) - (a.yTotal || 0) || (b.yClicks || 0) - (a.yClicks || 0);
      });

    let sumYClicks = 0;
    let sumYCost = 0;
    let sumYLeads = 0;
    const yActions = { call: yAdCalls, zalo: 0, form: 0, other: 0 };

    yPages.forEach(function (p) {
      sumYClicks += p.yClicks || 0;
      sumYCost += p.yCost || 0;
      sumYLeads += p.yTotal || 0;
      Object.keys(p.yTaps || {}).forEach(function (kind) {
        yActions[kind] = (yActions[kind] || 0) + (p.yTaps[kind] || 0);
      });
    });

    const otherClicks = Math.max(0, r.totals.y.clicks - sumYClicks);
    const otherCost = Math.max(0, r.totals.y.cost - sumYCost);
    const otherLeads = Math.max(0, Math.round(r.totals.y.conv - sumYLeads));

    const lines = [];
    yPages.forEach(function (p) {
      const c = p.yClicks || 0;
      const cost = p.yCost || 0;
      const leads = p.yTotal || 0;
      let leadStr = '0 lead.';
      if (leads > 0) {
        const cpl = Math.round(cost / leads);
        let note = '';
        if (cpl <= 50000) note = ' (chi phí cực tốt: ~' + vnd(cpl) + '/lead)';
        else if (cpl <= cfg.DEFAULT_TARGET_CPL) note = ' (chi phí tốt: ~' + vnd(cpl) + '/lead)';
        else note = ' (~' + vnd(cpl) + '/lead)';
        leadStr = 'mang về ' + num(leads) + ' lead' + note + '.';
      }
      lines.push(p.path + ': ' + plural(c, 'click') + ' (' + vndExact(cost) + ') ➔ ' + leadStr);
    });

    if (otherClicks > 0 || otherCost > 0 || (!yPages.length && r.totals.y.clicks > 0)) {
      lines.push(
        'Các trang / sitelink khác: ' + plural(otherClicks, 'click') + ' (' + vndExact(otherCost) + ') ➔ ' +
          (otherLeads > 0 ? 'mang về ' + num(otherLeads) + ' lead.' : '0 lead.')
      );
    }

    lines.push('📞 Calls (Cuộc gọi): ' + num(yActions.call) + ' tap');
    lines.push('💬 Zalo (Nhắn tin Zalo): ' + num(yActions.zalo) + ' tap');

    const formPages = r.taps.pages.filter(function (p) {
      return (p.taps.form || 0) > 0;
    });
    let formNote = '';
    if (yActions.form === 0 && formPages.length > 0) {
      const formDetails = formPages
        .map(function (p) {
          return 'trang ' + shortPageName(p.path) + ' vẫn giữ nguyên ở mức ' + num(p.taps.form) + (Number(p.taps.form) === 1 ? ' form' : ' forms');
        })
        .join(', ');
      formNote = ' (lũy kế form của ' + formDetails + ')';
    } else if (yActions.form > 0 && formPages.length > 0) {
      const formDetails = formPages
        .map(function (p) {
          return 'trang ' + shortPageName(p.path) + ': ' + num(p.taps.form) + ' forms';
        })
        .join(', ');
      formNote = ' (lũy kế: ' + formDetails + ')';
    }
    lines.push('📝 Webform (Điền form yêu cầu): ' + num(yActions.form) + ' form' + formNote);

    r.yesterdayTraffic = { lines: lines, pages: yPages, actions: yActions };
  }

  // Where ads and sitelinks land. Every one should open an /lp page; anything else is listed by name.
  r.landing.failed = r.errors.some(function (e) {
    return e.indexOf('ad destinations') === 0 || e.indexOf('sitelink destinations') === 0;
  });
  const lands = function (kind, where, label, urls) {
    const path = pagePath((urls || [])[0]);
    if (kind === 'Ad') r.landing.ads++;
    else r.landing.sitelinks++;
    if (path.indexOf('/lp/') !== 0) r.landing.off.push({ kind: kind, where: where, label: label, path: path });
  };
  data.liveAds.forEach(function (row) {
    lands('Ad', g(row, 'campaign.name') + ' › ' + g(row, 'adGroup.name'), '', g(row, 'adGroupAd.ad.finalUrls'));
  });
  const sitelink = function (where) {
    return function (row) {
      lands('Sitelink', where(row), g(row, 'asset.sitelinkAsset.linkText') || '', g(row, 'asset.finalUrls'));
    };
  };
  data.sitelinksAdGroup.forEach(sitelink(function (row) {
    return g(row, 'campaign.name') + ' › ' + g(row, 'adGroup.name');
  }));
  data.sitelinksCampaign.forEach(sitelink(function (row) {
    return g(row, 'campaign.name') + ' (campaign level)';
  }));
  data.sitelinksAccount.forEach(sitelink(function () {
    return 'account level';
  }));

  // Keywords
  const kwTexts = {};
  data.keywords.forEach(function (row) {
    const text = norm(g(row, 'adGroupCriterion.keyword.text'));
    const group = g(row, 'adGroup.name');
    const label = kw(text, g(row, 'adGroupCriterion.keyword.matchType')) + ' (' + group + ')';
    kwTexts[group + '|' + text] = true;
    const status = g(row, 'adGroupCriterion.approvalStatus');
    if (status && status !== 'APPROVED') {
      r.keywordNotes.push(label + ': ' + status.toLowerCase().replace(/_/g, ' '));
    }
    const qs = g(row, 'adGroupCriterion.qualityInfo.qualityScore');
    if (qs && Number(qs) <= cfg.QUALITY_SCORE_ALERT) {
      const parts = [];
      if (g(row, 'adGroupCriterion.qualityInfo.searchPredictedCtr') === 'BELOW_AVERAGE') parts.push('expected CTR');
      if (g(row, 'adGroupCriterion.qualityInfo.creativeQualityScore') === 'BELOW_AVERAGE') parts.push('ad relevance');
      if (g(row, 'adGroupCriterion.qualityInfo.postClickQualityScore') === 'BELOW_AVERAGE') parts.push('landing page');
      r.keywordNotes.push(label + ': Quality Score ' + qs + (parts.length ? ', below average on ' + parts.join(', ') : ''));
    }
  });
  const kstats = {};
  data.keywordStats.forEach(function (row) {
    const group = g(row, 'adGroup.name');
    const key = group + '|' + g(row, 'adGroupCriterion.criterionId');
    const m = metrics(row);
    let k = kstats[key];
    if (!k) {
      k = kstats[key] = {
        label: kw(norm(g(row, 'adGroupCriterion.keyword.text')), g(row, 'adGroupCriterion.keyword.matchType')),
        group: group,
        m: zero(),
      };
    }
    add(k.m, m);
  });
  Object.keys(kstats).forEach(function (key) {
    const k = kstats[key];
    const t = targetFor(k.group);
    if (t !== null && k.m.cost >= 3 * t && k.m.conv === 0) {
      r.keywordNotes.unshift(
        '🚩 ' + k.label + ' (' + k.group + '): ' + vnd(k.m.cost) + ' since tracking went live, no lead. Diagnose before pausing.'
      );
    }
  });

  // Search terms
  const firstSeen = {};
  terms.forEach(function (t) {
    if (!firstSeen[t.term] || t.firstSeen < firstSeen[t.term]) firstSeen[t.term] = t.firstSeen;
  });
  r.newYesterday = Object.keys(firstSeen).filter(function (k) {
    return firstSeen[k] === d.end;
  }).length;

  const blocks = {};
  const block = function (t, reason, source) {
    let b = blocks[t.term];
    if (!b) b = blocks[t.term] = { term: t.term, groups: [], campaignIds: [], clicks: 0, cost: 0, reason: reason, source: source };
    if (b.groups.indexOf(t.adGroup) < 0) b.groups.push(t.adGroup);
    if (b.campaignIds.indexOf(t.campaignId) < 0) b.campaignIds.push(t.campaignId);
    b.clicks += t.clicks;
    b.cost += t.cost;
  };
  const promoted = {};
  const verdicts = (ai && ai.verdicts) || {};

  terms.filter(isCandidate).forEach(function (t) {
    const hit = blockPhrase(t.term, cfg.BLOCK_PHRASES);
    const target = targetFor(t.adGroup);
    const v = verdicts[t.term];
    let blocked = false;
    if (t.leadConv === 0) {
      if (hit) {
        block(t, 'contains "' + hit + '"', 'rule');
        blocked = true;
      } else if (v && v.verdict === 'block') {
        block(t, v.reason, 'AI');
        blocked = true;
      } else if (target !== null && t.leadCost >= target) {
        // Relevant-looking but expensive: a person decides (runbook §7: diagnose before pausing).
        r.unsure.push(
          t.term + ' (' + t.adGroup + '): ' + vnd(t.leadCost) + ', ' + plural(t.clicks, 'click') +
            ', no lead. Block it, or check the page and who answered?'
        );
        return;
      }
    }
    if (blocked) return;

    if (t.leadConv >= 1) {
      const key = t.adGroup + '|' + t.term;
      if (!kwTexts[key] && !promoted[key]) {
        promoted[key] = true;
        r.promotes.push({ term: t.term, group: t.adGroup, why: plural(t.leadConv, 'lead'), source: 'rule' });
      }
      if (t.leadConv >= 3) r.pages.push(t.term + ' (' + plural(t.leadConv, 'lead') + ')');
    } else if (v && v.verdict === 'promote') {
      const group = v.adGroup || t.adGroup;
      const key = group + '|' + t.term;
      if (!kwTexts[key] && !promoted[key]) {
        promoted[key] = true;
        r.promotes.push({
          term: t.term,
          group: group,
          why: (group !== t.adGroup ? 'matched ' + t.adGroup + '; ' : '') + 'AI: ' + v.reason + ' (no lead yet)',
          source: 'AI',
        });
      }
    } else if (v && v.verdict === 'unsure') {
      r.unsure.push(t.term + ' (' + t.adGroup + '): ' + v.reason);
    }
  });
  r.blocks = Object.keys(blocks)
    .map(function (k) {
      return blocks[k];
    })
    .sort(function (a, b) {
      return b.cost - a.cost || b.clicks - a.clicks;
    });

  return r;
}

// ---------------------------------------------------------------- optional auto-apply

function applyNegatives(blocks, cfg) {
  if (!cfg.APPLY_NEGATIVES) return { mode: 'off', added: [], failed: [] };
  const preview = AdsApp.getExecutionInfo().isPreview();
  const added = [];
  const failed = [];
  blocks.slice(0, cfg.MAX_NEGATIVES_PER_RUN).forEach(function (b) {
    let ok = true;
    b.campaignIds.forEach(function (id) {
      try {
        const it = AdsApp.campaigns().withIds([Number(id)]).get();
        if (it.hasNext()) it.next().createNegativeKeyword('[' + b.term + ']');
      } catch (e) {
        ok = false;
        failed.push(b.term + ': ' + (e && e.message ? e.message : e));
      }
    });
    if (ok) added.push(b.term);
  });
  return { mode: preview ? 'preview' : 'on', added: added, failed: failed };
}

// ---------------------------------------------------------------- the report

function formatReport(r, d, cfg) {
  const L = [];
  const cap = cfg.MAX_ITEMS_PER_SECTION;
  const list = function (items, fmt) {
    items.slice(0, cap).forEach(function (x) {
      L.push('• ' + fmt(x));
    });
    if (items.length > cap) L.push('  +' + (items.length - cap) + ' more');
  };
  const t = r.totals;

  L.push('📣 HTP Google Ads · ' + dayLabel(d.end));
  L.push('');
  L.push('Today: ' + plural(t.y.clicks, 'click') + ' · ' + vnd(t.y.cost) + ' · ' + plural(t.y.conv, 'lead'));
  L.push('7 days: ' + plural(t.w.clicks, 'click') + ' · ' + vnd(t.w.cost) + ' · ' + plural(t.w.conv, 'lead') + perLead(t.w));
  if (d.leadDays > 0 && d.leadDays < cfg.LOOKBACK_DAYS) {
    L.push('Since tracking went live (' + plural(d.leadDays, 'day') + '): ' + vnd(t.lead.cost) + ' · ' + plural(t.lead.conv, 'lead') + perLead(t.lead));
  } else if (d.leadDays > 0) {
    L.push(cfg.LOOKBACK_DAYS + ' days: ' + vnd(t.lead.cost) + ' · ' + plural(t.lead.conv, 'lead') + perLead(t.lead));
  }
  L.push('"Leads" = call, Zalo and form taps Google counted. Cost per won job in the CRM is the verdict.');

  if (r.yesterdayTraffic && r.yesterdayTraffic.lines && r.yesterdayTraffic.lines.length) {
    L.push('');
    L.push('Lưu lượng hôm nay:');
    r.yesterdayTraffic.lines.forEach(function (line) {
      L.push(line);
    });
  }

  if (r.noConversionGoals) {
    L.push('');
    L.push('⚠️ The account has no conversion goals, so Google sees 0 leads and none of the lead rules below can work. Import the GA4 key events first (runbook §2b).');
  }

  L.push('');
  if (!r.blocks.length && !r.promotes.length && !r.unsure.length) {
    L.push('🔎 Search terms: nothing to act on ✅');
  }
  if (r.blocks.length) {
    L.push('🛑 Stop paying for (' + r.blocks.length + ')');
    list(r.blocks, function (b) {
      return b.term + ' · ' + b.groups.join('/') + ' · ' + plural(b.clicks, 'click') + ' ' + vnd(b.cost) + ' · ' +
        (b.source === 'AI' ? 'AI: ' : '') + b.reason;
    });
    const applied = r.applied || { mode: 'off', added: [], failed: [] };
    if (applied.mode === 'on' && applied.added.length) {
      L.push('Added as exact negatives: ' + applied.added.map(bracket).join(' '));
    } else if (applied.mode === 'preview' && applied.added.length) {
      L.push('Preview run: would add ' + applied.added.map(bracket).join(' '));
    } else {
      L.push('Paste into Keywords > Negative keywords (campaign level):');
      r.blocks.slice(0, cap * 3).forEach(function (b) {
        L.push(bracket(b.term));
      });
    }
    applied.failed.forEach(function (f) {
      L.push('⚠️ Could not add ' + f);
    });
    L.push('');
  }
  if (r.promotes.length) {
    L.push('⭐ Add as keywords (' + r.promotes.length + ')');
    list(r.promotes, function (p) {
      return bracket(p.term) + ' > ' + p.group + ' · ' + p.why;
    });
    L.push('');
  }
  if (r.pages.length) {
    L.push('🎯 Build a page (3+ leads, the ads → SEO loop): ' + r.pages.join(', '));
    L.push('');
  }
  if (r.unsure.length) {
    L.push('🤔 Your call (' + r.unsure.length + ')');
    list(r.unsure, function (u) {
      return u;
    });
    L.push('');
  }

  L.push('💰 Budget');
  list(r.budget, function (b) {
    return b;
  });
  if (r.adGroups.length) {
    L.push('');
    L.push('📊 Ad groups, 7 days');
    list(r.adGroups, function (a) {
      return a;
    });
  }
  if (r.taps.pages.length || r.taps.adCalls) {
    L.push('');
    L.push('📞 Taps by page, ' + (d.leadDays < cfg.LOOKBACK_DAYS ? 'since tracking went live' : cfg.LOOKBACK_DAYS + ' days'));
    list(r.taps.pages, function (p) {
      const parts = [];
      if (p.taps.call) parts.push(plural(p.taps.call, 'call'));
      if (p.taps.zalo) parts.push(num(p.taps.zalo) + ' Zalo');
      if (p.taps.form) parts.push(plural(p.taps.form, 'form'));
      if (p.taps.other) parts.push(num(p.taps.other) + ' other');
      let line = p.path + ' · ' + plural(p.clicks, 'click') + ' ' + vnd(p.cost) + ' · ' + (parts.join(', ') || 'no taps');
      // A page outside /lp: its clicks are from before the /lp switch, unless an ad or sitelink still lands there.
      if (p.path.indexOf('/lp/') !== 0 && p.lastClick) {
        line += ' · old page, last click ' + p.lastClick.slice(8, 10) + '/' + p.lastClick.slice(5, 7);
        if (p.lastClick >= cfg.LP_LIVE_FROM) line = '🚩 ' + line + ': an ad or sitelink still lands here';
      }
      return line;
    });
    if (r.taps.adCalls) L.push('• Call button on the ad itself (no page visit): ' + plural(r.taps.adCalls, 'tap'));
  }
  if (!r.landing.failed && (r.landing.ads || r.landing.sitelinks)) {
    L.push('');
    L.push('🔗 Where ads land now: ' + plural(r.landing.ads, 'ad') + ', ' + plural(r.landing.sitelinks, 'sitelink'));
    if (!r.landing.off.length) L.push('• All on /lp pages ✅');
    list(r.landing.off, function (o) {
      return '🚩 ' + o.kind + (o.label ? ' "' + o.label + '"' : '') + ' · ' + o.where + ' → ' + o.path + ': point it at its /lp page';
    });
  }
  if (r.keywordNotes.length) {
    L.push('');
    L.push('🔧 Keywords');
    list(r.keywordNotes, function (k) {
      return k;
    });
  }

  L.push('');
  const foot = ['New search terms today: ' + r.newYesterday];
  if (r.ai.claude) {
    foot.push(
      r.ai.judged
        ? "🤖 Claude is checking " + plural(r.ai.judged, 'open search term') + "; its read follows in a minute"
        : 'No open search terms for Claude to check'
    );
  } else if (r.ai.off) foot.push('AI check off, phrase list only');
  else if (r.ai.error) foot.push('⚠️ AI check failed: ' + r.ai.error + '. Phrase list only');
  else foot.push('AI checked ' + (r.ai.judged || 0) + ' terms');
  L.push(foot.join(' · '));
  r.errors.forEach(function (e) {
    L.push("⚠️ Couldn't read " + e);
  });
  const mode = (r.applied && r.applied.mode) || 'off';
  if (mode === 'on') L.push('Auto-apply on: negatives only, max ' + cfg.MAX_NEGATIVES_PER_RUN + '/day. Budgets, bids, keywords and ads untouched.');
  else if (mode === 'preview') L.push('Preview run: nothing in the account was changed.');
  else L.push('Suggest-only: nothing in the account was changed.');

  return L.join('\n');
}

// ---------------------------------------------------------------- Telegram

function sendTelegram(text, cfg) {
  if (!cfg.TELEGRAM_BOT_TOKEN || !cfg.TELEGRAM_CHAT_ID) {
    Logger.log('Telegram is not set up: the report is only in this log.');
    return;
  }
  chunk(text, 3900).forEach(function (part) {
    const payload = { chat_id: cfg.TELEGRAM_CHAT_ID, text: part, link_preview_options: { is_disabled: true } };
    if (cfg.TELEGRAM_THREAD_ID) payload.message_thread_id = Number(cfg.TELEGRAM_THREAD_ID);
    // Telegram has short outages (502 on 19/11). Retry a 429 or 5xx twice before giving up.
    let res;
    for (let attempt = 0; ; attempt++) {
      res = UrlFetchApp.fetch('https://api.telegram.org/bot' + cfg.TELEGRAM_BOT_TOKEN + '/sendMessage', {
        method: 'post',
        contentType: 'application/json',
        payload: JSON.stringify(payload),
        muteHttpExceptions: true,
      });
      const code = res.getResponseCode();
      if (attempt >= 2 || !(code === 429 || code >= 500)) break;
      Utilities.sleep(attempt === 0 ? 10000 : 30000);
    }
    if (res.getResponseCode() !== 200) {
      throw new Error('Telegram ' + res.getResponseCode() + ': ' + res.getContentText().slice(0, 200));
    }
  });
}

function chunk(text, max) {
  const out = [];
  let cur = '';
  text.split('\n').forEach(function (line) {
    while (line.length > max) {
      if (cur) {
        out.push(cur);
        cur = '';
      }
      out.push(line.slice(0, max));
      line = line.slice(max);
    }
    if (cur && cur.length + 1 + line.length > max) {
      out.push(cur);
      cur = line;
    } else {
      cur = cur ? cur + '\n' + line : line;
    }
  });
  if (cur) out.push(cur);
  return out;
}

// ---------------------------------------------------------------- helpers

function g(o, path) {
  return path.split('.').reduce(function (v, k) {
    return v === null || v === undefined ? undefined : v[k];
  }, o);
}

function micros(v) {
  return Number(v || 0) / 1e6;
}

function zero() {
  return { cost: 0, clicks: 0, imp: 0, conv: 0 };
}

function metrics(row) {
  return {
    cost: micros(g(row, 'metrics.costMicros')),
    clicks: Number(g(row, 'metrics.clicks') || 0),
    imp: Number(g(row, 'metrics.impressions') || 0),
    conv: Number(g(row, 'metrics.conversions') || 0),
  };
}

function add(a, b) {
  a.cost += b.cost;
  a.clicks += b.clicks;
  a.imp += b.imp;
  a.conv += b.conv;
}

function norm(s) {
  return String(s || '').normalize('NFC').toLowerCase().trim().replace(/\s+/g, ' ');
}

function fold(s) {
  return norm(s).normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd');
}

function words(s) {
  return fold(s).split(/[^a-z0-9]+/).filter(Boolean);
}

function blockPhrase(term, phrases) {
  const hay = ' ' + words(term).join(' ') + ' ';
  for (let i = 0; i < phrases.length; i++) {
    if (hay.indexOf(' ' + words(phrases[i]).join(' ') + ' ') >= 0) return phrases[i];
  }
  return null;
}

// "https://hungthanhphat.vn/lp/cua-cuon-can-tho?x=1" -> "/lp/cua-cuon-can-tho"
function pagePath(url) {
  const m = String(url || '').match(/^[a-z]+:\/\/[^\/?#]+([^?#]*)/i);
  if (!m) return String(url || '(no page)');
  return m[1].replace(/\/+$/, '') || '/';
}

// GA4 imports are named after the site's events: call_click, zalo_click, form_submit.
function tapKind(name) {
  if (/zalo/i.test(name)) return 'zalo';
  if (/call|gọi/i.test(name)) return 'call';
  if (/form|submit/i.test(name)) return 'form';
  return 'other';
}

function kw(text, matchType) {
  if (matchType === 'EXACT') return '[' + text + ']';
  if (matchType === 'PHRASE') return '"' + text + '"';
  return text;
}

function bracket(term) {
  return '[' + term + ']';
}

function vnd(v) {
  v = Math.round(v || 0);
  if (Math.abs(v) >= 1e6) return '₫' + (v / 1e6).toFixed(2).replace(/\.?0+$/, '').replace('.', ',') + 'tr';
  if (Math.abs(v) >= 1000) return '₫' + Math.round(v / 1000) + 'k';
  return '₫' + v;
}

function num(x) {
  x = Number(x || 0);
  return Number.isInteger(x) ? String(x) : x.toFixed(1);
}

function plural(n, word) {
  return num(n) + ' ' + word + (Number(n) === 1 ? '' : 's');
}

function pct(x) {
  return Math.round(x * 100) + '%';
}

function perLead(m) {
  return m.conv > 0 ? ' · ' + vnd(m.cost / m.conv) + '/lead' : '';
}

function dayLabel(ymd) {
  const day = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'][new Date(ymd + 'T00:00:00Z').getUTCDay()];
  return day + ' ' + ymd.slice(8, 10) + '/' + ymd.slice(5, 7);
}

function vndExact(v) {
  return '₫' + String(Math.round(v || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
}

function shortPageName(path) {
  if (/bang-gia-cua-keo/i.test(path)) return 'bảng giá cửa kéo';
  if (/bang-gia-cua-cuon/i.test(path)) return 'bảng giá cửa cuốn';
  if (/bang-gia-nhom-kinh/i.test(path)) return 'bảng giá nhôm kính';
  if (/sua-cua-cuon/i.test(path)) return 'sửa cửa cuốn';
  if (/cua-keo/i.test(path)) return 'cửa kéo';
  if (/cua-cuon/i.test(path)) return 'cửa cuốn';
  if (/nhom-kinh/i.test(path)) return 'nhôm kính';
  return path.replace(/^\/lp\//, '').replace(/\/$/, '');
}
