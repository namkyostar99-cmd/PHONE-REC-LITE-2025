(function () {
  "use strict";

  /* ── 진행상황 추적 ───────────────────────────────── */
  const REQUIRED = ["budget", "usage", "priority", "brand"];
  const progressFill = document.getElementById("progressFill");
  const progressText = document.getElementById("progressText");
  const submitBtn    = document.getElementById("submitBtn");
  const submitHint   = document.getElementById("submitHint");
  const form         = document.getElementById("surveyForm");
  if (!form) return;

  /* 완료된 섹션 수 계산 */
  function countDone() {
    var done = 0;
    if (form.querySelector('input[name="budget"]:checked'))  done++;
    if (form.querySelector('input[name="usage"]:checked'))   done++;
    if (document.getElementById("rank1Input").value !== "")  done++;  // priority: 1순위 이상 선택
    if (form.querySelector('input[name="os_pref"]:checked')) done++;  // brand 카드 = os 선택
    return done;
  }

  function updateProgress() {
    var done  = countDone();
    var total = REQUIRED.length;
    if (progressFill) progressFill.style.width = (done / total * 100) + "%";
    if (progressText) progressText.textContent  = done;

    if (done === total) {
      submitBtn.disabled    = false;
      submitHint.textContent = "✅ 모든 항목이 선택되었습니다!";
      submitHint.style.color = "var(--neon)";
    } else {
      submitBtn.disabled    = true;
      submitHint.textContent = (total - done) + "개 항목을 더 선택해 주세요";
      submitHint.style.color = "var(--text-dim)";
    }
  }

  /* 카드 answered 표시 */
  form.addEventListener("change", function (e) {
    if (e.target.type === "radio") {
      var card = e.target.closest(".question-card");
      if (card) card.classList.add("answered");
      updateProgress();
    }
  });

  /* ── 우선순위 순위 선택 로직 ─────────────────────── */
  var rankState  = [];   // [{rank:1,feature:'camera'}, ...]
  var rank1Input = document.getElementById("rank1Input");
  var rank2Input = document.getElementById("rank2Input");
  var rank3Input = document.getElementById("rank3Input");
  var rankStatus = document.getElementById("rankStatus");
  var rankGrid   = document.getElementById("rankGrid");
  var resetBtn   = document.getElementById("rankResetBtn");

  var RANK_LABELS = {1: "1순위", 2: "2순위", 3: "3순위"};
  var RANK_CLASS  = {1: "r1-active", 2: "r2-active", 3: "r3-active"};
  var RANK_STATUS = [
    "기능을 클릭해 1순위부터 순서대로 선택하세요",
    "✅ 1순위 선택 완료 — 2순위를 선택하세요 (또는 결과 확인)",
    "✅ 1·2순위 선택 완료 — 3순위를 선택하세요 (또는 결과 확인)",
    "✅ 1·2·3순위 모두 선택 완료!"
  ];

  function syncRankInputs() {
    var feats = {1:"",2:"",3:""};
    rankState.forEach(function(s){ feats[s.rank] = s.feature; });
    rank1Input.value = feats[1];
    rank2Input.value = feats[2];
    rank3Input.value = feats[3];

    /* priority 카드 answered 처리 */
    var card = document.querySelector('.priority-card');
    if (rankState.length > 0 && card) card.classList.add("answered");
    if (rankState.length === 0 && card) card.classList.remove("answered");

    rankStatus.textContent = RANK_STATUS[rankState.length];
    updateProgress();
  }

  function renderRankItems() {
    var items = rankGrid.querySelectorAll(".rank-item");
    items.forEach(function(item) {
      var feat  = item.dataset.feature;
      var state = rankState.find(function(s){ return s.feature === feat; });
      var badge = item.querySelector(".ri-badge");

      /* 클래스 초기화 */
      item.classList.remove("r1-active","r2-active","r3-active","rank-selected");

      if (state) {
        item.classList.add(RANK_CLASS[state.rank], "rank-selected");
        badge.textContent = RANK_LABELS[state.rank];
      } else {
        badge.textContent = "";
        /* 3개 다 찼으면 나머지 dim */
        if (rankState.length >= 3) {
          item.classList.add("rank-dim");
        } else {
          item.classList.remove("rank-dim");
        }
      }
    });
  }

  if (rankGrid) {
    rankGrid.addEventListener("click", function(e) {
      var item = e.target.closest(".rank-item");
      if (!item) return;
      var feat = item.dataset.feature;

      var existIdx = rankState.findIndex(function(s){ return s.feature === feat; });

      if (existIdx >= 0) {
        /* 이미 선택된 항목 클릭 → 제거하고 이후 순위 당김 */
        var removedRank = rankState[existIdx].rank;
        rankState.splice(existIdx, 1);
        /* 제거된 순위보다 높은 번호 순위들을 1씩 앞당김 */
        rankState.forEach(function(s){
          if (s.rank > removedRank) s.rank--;
        });
      } else {
        /* 새 항목 클릭 */
        if (rankState.length >= 3) return;   /* 3개 이상 선택 불가 */
        rankState.push({ rank: rankState.length + 1, feature: feat });
      }

      renderRankItems();
      syncRankInputs();
    });
  }

  if (resetBtn) {
    resetBtn.addEventListener("click", function(e) {
      e.preventDefault();
      rankState = [];
      renderRankItems();
      syncRankInputs();
    });
  }

  /* ── 브랜드 체크박스 시각 피드백 ─────────────────── */
  document.querySelectorAll(".brand-cb").forEach(function(cb) {
    cb.addEventListener("change", function() {
      var chip = cb.closest(".brand-chip-label").querySelector(".brand-chip");
      if (cb.checked) chip.classList.add("checked");
      else            chip.classList.remove("checked");
    });
  });

  /* 초기화 */
  updateProgress();
  syncRankInputs();
})();
