import os
from pathlib import Path

version = os.environ.get("VERSION", "1.5.3")
assert all(c.isalnum() or c in ".-_" for c in version)
p = Path("flutter/lib/desktop/pages/desktop_setting_page.dart")
s = p.read_text(encoding="utf-8")
anchor = "child: _Card(title: translate('About RustDesk'), children: ["
assert s.count(anchor) == 1
s = s.replace(anchor, "child: _Card(title: 'О приложении rd.itios', children: [", 1)
anchor = "'Copyright © ${DateTime.now().toString().substring(0, 4)} Purslane Tech Pte. Ltd.\\n$license'"
assert s.count(anchor) == 1
s = s.replace(
    anchor,
    "'rd.itios — свободное приложение для удалённой помощи\\nВерсия __RD_ITIOS_VERSION__\\nНа основе RustDesk\\nАвтор и правообладатель доработок rd.itios: Король Александр Валерьевич\\nРазработка и сопровождение: ИТИОС\\nИП Король Александр Валерьевич\\nИНН 161600840452 · ОГРНИП 325169000219830\\nПоддержка: support@itios.ru\\nОбщие вопросы: info@itios.ru\\nТелефон: +7 96 3636 3030\\nCopyright © ${DateTime.now().toString().substring(0, 4)} Purslane Tech Pte. Ltd.\\n$license'",
    1,
)
anchor = "translate('Slogan_tip'),"
s = s.replace(anchor, "'Поддержка: rd.itios.ru',", 1)
# Visible source/license link next to the existing support website link.
anchor = "              Container(\n                decoration: const BoxDecoration(color: Color(0xFF2c8cff)),"
replacement = """              InkWell(
                  onTap: () { launchUrlString('https://rd.itios.ru/about/#developer'); },
                  child: const Text('Разработчик и реквизиты', style: linkStyle)
                      .marginSymmetric(vertical: 4.0)),
              InkWell(
                  onTap: () { launchUrlString('https://rd.itios.ru/source/'); },
                  child: const Text('Исходный код и лицензия AGPL-3.0', style: linkStyle)
                      .marginSymmetric(vertical: 4.0)),
              Container(
                decoration: const BoxDecoration(color: Color(0xFF2c8cff)),"""
assert s.count(anchor) == 1
s = s.replace(anchor, replacement, 1)
s = s.replace("__RD_ITIOS_VERSION__", version)
p.write_text(s, encoding="utf-8")
print("rd.itios About updated; upstream copyright and license retained")

# Mobile About needs wrapping and scrolling for the full attribution on small screens.
p = Path("flutter/lib/mobile/pages/settings_page.dart")
s = p.read_text(encoding="utf-8")
start = s.index("void showAbout(OverlayDialogManager dialogManager) {")
end = s.index("\nclass ScanButton", start)
mobile = r"""void showAbout(OverlayDialogManager dialogManager) {
  dialogManager.show((setState, close, context) {
    Widget link(String label, String url) => InkWell(
      onTap: () async { await launchUrl(Uri.parse(url)); },
      child: Padding(padding: EdgeInsets.symmetric(vertical: 8),
        child: Text(label, style: TextStyle(decoration: TextDecoration.underline))));
    return CustomAlertDialog(
      title: Text('О приложении rd.itios'),
      content: SingleChildScrollView(child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('Версия: $version'),
          SizedBox(height: 12),
          Text('rd.itios — свободное приложение для удалённой помощи\n'
            'На основе RustDesk\n\n'
            'Автор и правообладатель доработок rd.itios: Король Александр Валерьевич\n'
            'Разработка и сопровождение: ИТИОС\n'
            'ИП Король Александр Валерьевич\n'
            'ИНН 161600840452 · ОГРНИП 325169000219830\n'
            'Поддержка: support@itios.ru\n'
            'Общие вопросы: info@itios.ru\n'
            'Телефон: +7 96 3636 3030\n\n'
            'Copyright © Purslane Tech Pte. Ltd.\n'
            'GNU AGPL v3. Приложение предоставляется без гарантий согласно лицензии.'),
          link('Разработчик и реквизиты', 'https://rd.itios.ru/about/#developer'),
          link('Исходный код и лицензия', 'https://rd.itios.ru/source/'),
        ])),
      actions: [],
    );
  }, clickMaskDismiss: true, backDismiss: true);
}
"""
s = s[:start] + mobile + s[end:]
p.write_text(s, encoding="utf-8")

p = Path("src/ui/index.tis")
s = p.read_text(encoding="utf-8")
anchor = "Copyright &copy; 2026 Purslane Tech Pte. Ltd."
assert s.count(anchor) == 1
details = (
    "rd.itios — на основе RustDesk<br />"
    "Автор и правообладатель доработок: Король Александр Валерьевич<br />"
    "Разработка и сопровождение: ИТИОС, ИП Король Александр Валерьевич<br />"
    "ИНН 161600840452; ОГРНИП 325169000219830<br />"
    "support@itios.ru; info@itios.ru; +7 96 3636 3030<br />"
    "<div .link .custom-event url='https://rd.itios.ru/about/#developer'>Разработчик и реквизиты</div>"
    "<div .link .custom-event url='https://rd.itios.ru/source/'>Исходный код и лицензия GNU AGPL v3</div>"
    "Без гарантий согласно лицензии.<br />"
)
s = s.replace(anchor, details + anchor, 1)
p.write_text(s, encoding="utf-8")
print("Mobile and Sciter attribution updated")
