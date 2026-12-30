// Google Apps Script. Create one unpublished form per script project.
function createReviewerForm() {
  const props = PropertiesService.getScriptProperties();
  const key = 'BCP_REVIEWER_FORM_ID';
  const oldId = props.getProperty(key);
  if (oldId) {
    console.log(FormApp.openById(oldId).getEditUrl());
    return;
  }
  const form = FormApp.create('埋蔵文化財包蔵地の該否照会｜判定協力者の登録', false);
  props.setProperty(key, form.getId());
  form.setDescription([
    '公立小松大学 次世代考古学研究センター　野口 淳',
    '自治体の案内文をお一人20件ずつ、同じ原文を3名ずつ独立して判定する調査です。こちらは事前登録用です。判定シートは別途ご案内します。',
    'ご協力は任意です。同意されない場合は送信せずに閉じてください。氏名・所属先名・メールアドレスは記入しないでください。',
    '回答は協力者IDで管理し、担当の割り当てと本研究の分析に利用します。氏名・連絡先との対応表は別に保管し、個人が特定されない形で結果を公表します。除外コードは担当の調整にのみ使います。',
    '設問に答えにくい場合は「回答しない」を選択できます。参加の中止、訂正・撤回、お問い合わせは依頼メールへの返信でお知らせください。'
  ].join('\n\n'));
  form.setCollectEmail(false).setPublishingSummary(false).setShowLinkToRespondAgain(false);
  form.setConfirmationMessage('ご回答ありがとうございました。後日、担当する20件の判定シートをご案内します。');
  form.addCheckboxItem().setTitle('参加同意').setChoiceValues(['説明を読み、協力に同意します']).setRequired(true);
  form.addTextItem().setTitle('協力者ID').setHelpText('個別にお知らせしたP01〜P15を半角で入力してください。')
    .setValidation(FormApp.createTextValidation().requireTextMatchesPattern('^P(0[1-9]|1[0-5])$').build()).setRequired(true);
  function question(name,help,choices) {
    form.addMultipleChoiceItem().setTitle(name).setHelpText(help).setChoiceValues(choices.concat(['回答しない'])).setRequired(true);
  }
  question('行政勤務経験','現在と過去を含め、埋蔵文化財行政に携わった勤務先の区分を選んでください。',['都道府県','市区町村','両方','なし']);
  question('行政経験年数','埋蔵文化財行政に携わった通算年数を選んでください。',['なし','5年未満','5年以上10年未満','10年以上20年未満','20年以上']);
  question('該否照会対応','包蔵地の該否照会を受ける側でのご経験です。主担当の経験があれば主担当を選んでください。',['主担当','補助・兼務','なし']);
  question('遺跡地図・GIS','遺跡地図や文化財GISの整備・運用に携わった経験はありますか。',['あり','なし']);
  form.addCheckboxItem().setTitle('経験地域').setHelpText('埋蔵文化財行政に携わった地域をすべて選んでください。「該当なし」「回答しない」は単独で選んでください。')
    .setChoiceValues(['北海道','東北','関東','中部','近畿','中国','四国','九州・沖縄','該当なし','回答しない']).setRequired(true);
  form.addTextItem().setTitle('除外自治体コード')
    .setHelpText('任意。勤務歴や原文の作成経験などから判定を避けたい自治体があれば、5桁の自治体コードを半角スペース区切りで入力してください。都道府県は末尾000で、県自身の案内だけを除外します。コードが不明な場合は空欄にし、依頼者へ別途お知らせください。')
    .setValidation(FormApp.createTextValidation().requireTextMatchesPattern('^[0-9]{5}( [0-9]{5})*$').build()).setRequired(false);
  console.log(form.getEditUrl());
}
