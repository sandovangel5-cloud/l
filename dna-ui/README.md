# DNA UI

Общ дизайн за помощните приложения: вадене на карти, 3D инструменти, Revit скриптове.
Отвори `demo.html`, за да видиш всички елементи.

| Файл | За какво е |
|---|---|
| `tokens.json` | Единственото място за цветове, шрифтове и размери |
| `dna.css` | За уеб приложения |
| `DNA.Light.xaml`, `DNA.Dark.xaml` | За WPF прозорци в pyRevit |
| `build.py` | Обновява горните файлове след промяна: `python3 build.py` |

## Уеб приложение

```html
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="dna.css">
<div class="d-app">
  <header class="d-top"><h1>Име на приложението</h1></header>
  <aside class="d-side">
    <div class="d-group"><label class="d-field"><span>Мащаб</span><input class="d-input"></label></div>
    <div class="d-act"><button class="d-btn d-btn--main">Извади картата</button></div>
  </aside>
  <main class="d-work"></main>
  <footer class="d-status">Готово</footer>
</div>
```

За приложение в един файл сложи `<style>/*DNA*//*END DNA*/</style>`. `build.py` влага стила във всеки `*/index.html` с тези маркери.

Темата следва системата. За ръчен избор сложи `data-theme="light"` или `"dark"` на `<html>`.

## pyRevit

```python
import os
import clr
clr.AddReference("PresentationFramework")
from System.IO import File
from System.Windows.Markup import XamlReader
from pyrevit import forms

class Window(forms.WPFWindow):
    def __init__(self, xaml, theme):
        forms.WPFWindow.__init__(self, xaml)
        stream = File.OpenRead(theme)
        try:
            self.Resources.MergedDictionaries.Add(XamlReader.Load(stream))
        finally:
            stream.Close()

here = os.path.dirname(__file__)
Window(os.path.join(here, "ui.xaml"), os.path.join(here, "DNA.Light.xaml")).ShowDialog()
```

Бутони, полета, чекбоксове и списъци взимат стила сами. За останалото ползвай `DynamicResource`,
защото темата се зарежда след прозореца:

```xml
<Window Style="{DynamicResource DnaWindow}" ...>
  <TextBlock Style="{DynamicResource DnaTitle}" Text="Ревизии"/>
  <Button Style="{DynamicResource DnaMain}" Content="Приложи ревизията"/>
```

Ако Inter не е инсталиран на компютъра, Windows показва Segoe UI.

## Правила

1. Настройките са вляво, работното поле е вдясно, състоянието е долу.
2. Един главен бутон на екран, винаги долу в панела.
3. Бутонът казва какво ще стане: „Извади картата“, а не „ОК“.
4. Акцентът е само за главното действие и избраното. Червеното е само за грешки и изтриване.
5. Координати, размери и мащаби са с JetBrains Mono (`d-num`).
6. Без цветове и размери извън `tokens.json`.
