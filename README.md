<div align="center">

# 🪟 waydroid-native

**Android uygulamalarını Linux'ta gerçek pencere gibi çalıştıran, kuran ve yöneten araç.**

*Waydroid + KDE Plasma Wayland için sıfır sürtünmeli, masaüstü-merkezli bir deneyim.*

[![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![PyQt6](https://img.shields.io/badge/GUI-PyQt6-41cd52.svg)](https://www.riverbankcomputing.com/software/pyqt/)
[![License](https://img.shields.io/badge/license-GPL--3.0-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Arch%20%2F%20CachyOS-1793D1.svg)](https://cachyos.org/)
[![Waydroid](https://img.shields.io/badge/Waydroid-1.6%2B-orange.svg)](https://waydro.id/)

</div>

---

## ❓ Bu proje ne işe yarar?

Waydroid harika bir şey: Linux çekirdeği üzerinde **container** olarak Android çalıştırıyor, GPU'yu paylaşıyor, neredeyse yerel hızda. Ama varsayılan kullanım deneyimi bir Linux kullanıcısı için yorucu:

- 🟥 Tüm Android tek, kocaman, sabit boyutlu bir pencerede açılır.
- 🟥 Her uygulamayı Waydroid launcher'ından bulup tıklamanız gerekir.
- 🟥 Bir yazı kutusuna tıkladığınızda **Waydroid'in sanal klavyesi** zaten açık olan KDE klavyenizin üstüne çıkar.
- 🟥 Sola kaydırınca **Google Discover (-1 ekran)** ile karşılaşırsınız — masaüstü iş akışınızı bozar.
- 🟥 Kurulum sonrası container çalışıyor olabilir ama **uygulamalar internete çıkamaz** (NAT, FORWARD, firewall sorunları).
- 🟥 Çoklu uygulama açtığınızda hepsi aynı tek pencerede sıkışır; KWin ile etkileşim minimumdur.

**`waydroid-native`** bu sürtünmenin tamamını ortadan kaldırır:

> Android uygulamalarını **`.desktop` kısayoruyla menüye ekler**, `KWin` tarafından yönetilen **boyutlandırılabilir, sürüklenebilir, snap-edilebilir gerçek pencereler** olarak açar — tıpkı Firefox veya Dolphin gibi.

---

## ✨ Özellikler

### 🪟 Yerel pencere deneyimi
- `persist.waydroid.multi_windows=true` propu ile her aktivite kendi Wayland yüzeyinde açılır.
- KWin tam pencere yönetimi sunar: **boyutlandırma, taşıma, snap, sanal masaüstü, Aktiviteler, Pencere Kuralları**.
- `.desktop` dosyalarında `StartupWMClass` etiketi → KDE pencereyi doğru ikona bağlar.

**Neden böyle?** Multi-window propu Waydroid'in resmi yoludur; her aktiviteyi ayrı `wl_surface` olarak gönderir, bu da her birini KWin için bağımsız bir pencere yapar.

### 📋 Masaüstü menüsüne ekleme (.desktop)
- Uygulama adıyla aratırsınız → seçersiniz → **otomatik ikon çıkarılır** ve `.desktop` üretilir.
- Konum: `~/.local/share/applications/waydroid-native/` (kullanıcı seviyesinde, sudo gerekmez).
- `update-desktop-database` ile menü anında yenilenir.

**Neden böyle?** KDE Plasma menüsü, Krunner ve diğer launcher'ların hepsi XDG `.desktop` standardını okur; sistem geneline yazmak yerine kullanıcı dizinine yazarak sudo'dan kaçınırız ve her kullanıcı kendi kısayollarını yönetir.

### ⌨️ Yazı alanlarında Waydroid klavyesi açılmaz
İki katmanlı çözüm uygulanır:
1. `settings put secure show_ime_with_hard_keyboard 0` — Android'e "donanım klavyesi bağlı" sinyali → yazılım klavyesi gizlenir.
2. Aktif IME `ime disable` ile devre dışı bırakılır → KDE'nin sistem klavyesi tuş vuruşlarını doğrudan Android'e gönderir.

**Neden böyle?** Sadece `show_ime_with_hard_keyboard=0` her uygulamada işe yaramayabilir (bazıları `requestShowSelf()` çağırır). IME'yi tamamen disable etmek garanti çözümdür; yine açmak istersen `tweaks ime-on` tek komut.

### ➖ Sola kaydırınca Discover (-1 ekran) görünmez
- VANILLA imajda Pixel Launcher zaten yok → -1 ekran yok.
- Multi-window modunda launcher hiç görünmediği için pratik etki sıfır.
- GAPPS imajında Pixel Launcher kullanılıyorsa: `pm disable-user com.google.android.apps.nexuslauncher` ve varsayılan launcher'ın `com.android.launcher3` olarak ayarlanması önerilir.

**Neden böyle?** Discover, Pixel Launcher'ın bir özelliğidir; üstüne aşılanmış bir Google App overlay'idir. Launcher'ı değiştirmek tek temiz çözümdür çünkü hiçbir public API ile devre dışı bırakılamaz.

### 🎯 Sadece açtığın uygulama görünür
- `waydroid app launch <pkg>` ile yalnızca o aktivite açılır.
- Full Android session penceresi (anasayfa, durum çubuğu, vb.) gösterilmez; container arka planda çalışır.
- Session yoksa otomatik başlatılır ve hazır olana kadar beklenir (max 30 sn).

**Neden böyle?** Multi-window aktif olduğunda Waydroid her aktivite için ayrı pencere üretir; başka hiçbir şey ekrana çıkmaz. Bu davranış Linux uygulama kullanım modeliyle birebir örtüşür.

### 🛠️ Tek tıkla Waydroid kurulumu (CachyOS / Arch)
GUI'de "Kurulum" sekmesi veya CLI'de `waydroid-native install --variant VANILLA|GAPPS` şu adımları yapar:

1. `pacman -Syu --needed waydroid` (yetki yükseltme: `pkexec`)
2. `binder_linux` modülü kontrolü; gerekirse `modprobe` (CachyOS çekirdeğinde gömülü gelir)
3. `waydroid init -s VANILLA|GAPPS` → image indirme
4. `systemctl enable --now waydroid-container.service`

**Neden böyle?** Resmi Waydroid wiki adımlarını otomatize eder; iki farklı imaj seçimi (Google servisli/servissiz) sunar. Yetki için `pkexec` (Polkit) kullanılır → KDE zaten Polkit ajanı sağlar, terminal şifre istemeden GUI dialogu çıkar.

### 🌐 İnternet sorunu otomatik tanı + onarımı
`waydroid-native doctor [--fix]` şu zinciri kurar:

| Adım | Eylem | Neden |
|---|---|---|
| **ip_forward** | `sysctl net.ipv4.ip_forward=1` (kalıcı: `/etc/sysctl.d/99-waydroid-native.conf`) | Container'dan dışa NAT için Linux'un IP yönlendirmesi açık olmalı |
| **iptables FORWARD** | `waydroid0` arayüzü için `FORWARD ACCEPT` (in/out) | Modern dağıtımlarda varsayılan FORWARD politikası DROP olabilir |
| **iptables NAT** | `192.168.240.0/24 → MASQUERADE` (POSTROUTING) | Waydroid alt ağı dış IP'ye maskelenmeli |
| **UFW** | `DEFAULT_FORWARD_POLICY=ACCEPT`, `ufw route allow in/out on waydroid0` | UFW iptables FORWARD'ı override eder; ayrıca route kuralı şart |
| **firewalld** | `waydroid0` arayüzü `trusted` zone'a eklenir | firewalld kendi nftables setlerini kullanır; trusted zone tüm trafiği kabul eder |
| **DNS** | `persist.waydroid.fake_wifi=1` + `setprop net.dns1 1.1.1.1` | Bazı uygulamalar Wi-Fi yokluğunda ağ kullanmaz; DNS prop'u ise resolv.conf'tan bağımsız çözücü ayarlar |

**Neden böyle?** Waydroid Wiki'deki "no internet" sorunu üç farklı firewall yığınıyla çakışabilir (UFW, firewalld, çıplak iptables/nftables). Tek script üçünü de algılayıp uygular; var olan kuralı tekrar eklemez (`-C` ile kontrol).

### 🔍 Akıllı uygulama arama + ikon çıkarma
- `waydroid app list` çıktısı ad+paket+activity olarak parse edilir.
- Arama sonuçları **skor sıralı** döner: tam eşleşme → başlangıç eşleşmesi → içerik eşleşmesi.
- İkon, APK'dan `aapt2` ile çıkartılır (`/var/lib/waydroid/data/app` altında bulunur, root erişimi pkexec ile alınır).
- İkon yoksa generic `android` ikon kullanılır.

**Neden böyle?** Waydroid'in dahili ikon export mekanizması her sürümde tutarlı değildir; APK'dan doğrudan çıkarmak en güvenilir yoldur. `aapt2` Android SDK'nın bir parçasıdır (`pacman -S android-tools`).

### 🔁 Çift mod desteği
- **Multi-window (varsayılan):** `waydroid app launch` + KWin pencere yönetimi.
- **Cage / Weston (deneysel):** Her uygulama izole, tek pencereli compositor'da. Çekirdek deneyim için ideal değildir ama hibrit kullanım senaryolarında işe yarar.

**Neden böyle?** Bazı uygulamalar multi-window'da garip davranabilir (oyunlar, OEM-customized launchers); cage modu fallback olarak vardır.

---

## 📦 Gereksinimler

| Bileşen | Sürüm / Notlar |
|---|---|
| OS | Arch Linux veya türevi (CachyOS önerilir — `binder_linux` çekirdekte gömülü) |
| Python | 3.11+ |
| PyQt6 | `pacman -S python-pyqt6` veya `pip install PyQt6` |
| Waydroid | 1.4+ (otomatik kurulur) |
| Compositor | KDE Plasma 5/6 Wayland (önerilir) — KWin |
| (opsiyonel) `cage` | İzole mod için: `pacman -S cage` |
| (opsiyonel) `aapt2` | İkon çıkarma için: `pacman -S android-tools` |

---

## 🚀 Kurulum

```bash
git clone https://github.com/Tinlera/waydroid-native.git
cd waydroid-native
pip install --user .
```

Ana arayüzü uygulama menüsüne ekleme:

```bash
install -Dm644 data/waydroid-native.desktop ~/.local/share/applications/waydroid-native.desktop
update-desktop-database ~/.local/share/applications/
```

`~/.local/bin` `PATH` içinde olmalı (CachyOS'ta zaten vardır).

---

## 🖥️ Kullanım

### GUI

```bash
waydroid-native
```

Sol menüde dört sayfa:

| Sayfa | İçerik |
|---|---|
| **Durum** | Binary, binder, container, session bilgileri + hızlı network tanı/onarım |
| **Kurulum** | Image variant seçimi (VANILLA/GAPPS) + tek tuş kurulum + tweaks uygulama |
| **Uygulama Ekle** | Arama kutusu + sonuç listesi + "Masaüstüne Ekle" butonu (★ işareti zaten ekli olanları gösterir) |
| **Ayarlar** | Pencere modu, IME bastırma, feed kapatma, image variant, KWin kuralları |

### CLI

```bash
# Yardım
waydroid-native --help

# Durum
waydroid-native status

# Kurulum
waydroid-native install --variant VANILLA      # ya da GAPPS

# Network tanı + onarım
waydroid-native doctor                 # sadece tanı
waydroid-native doctor --fix           # otomatik onar

# Önerilen tweaks (multi_windows + IME bastır + feed kapat)
waydroid-native tweaks apply

# Tekil tweaks
waydroid-native tweaks ime-off         # Waydroid klavyesini bastır
waydroid-native tweaks ime-on          # eski haline döndür
waydroid-native tweaks mw-on           # multi_windows aç
waydroid-native tweaks mw-off          # kapat
waydroid-native tweaks feed-off        # -1 ekranı kapatma denemesi

# Uygulama listesi / arama
waydroid-native list
waydroid-native list whatsapp

# Masaüstüne ekleme (ad veya paket adı ile)
waydroid-native add WhatsApp
waydroid-native add com.whatsapp --first   # birden fazla eşleşmede ilkini al

# Pencereyi başlat
waydroid-native launch com.whatsapp
waydroid-native launch com.whatsapp --mode=cage

# Kaldırma (.desktop + ikon)
waydroid-native remove com.whatsapp

# Ayarlar
waydroid-native settings --show
waydroid-native settings --set launcher_mode=cage --set suppress_ime=false
```

---

## 🧠 Mimari

```
┌─────────────────────────────────────────────────────────────┐
│                         Kullanıcı                           │
└──────────────┬──────────────────────────────────────┬───────┘
               │                                      │
        ┌──────▼─────┐                         ┌──────▼─────┐
        │   GUI      │                         │   CLI      │
        │  (PyQt6)   │                         │ (argparse) │
        └──────┬─────┘                         └──────┬─────┘
               │                                      │
               └───────────┬──────────────────────────┘
                           │
              ┌────────────▼─────────────┐
              │   waydroid_native core   │
              │  config | privilege      │
              └────────────┬─────────────┘
                           │
        ┌──────────┬───────┼────────┬──────────┬──────────┐
        │          │       │        │          │          │
   ┌────▼───┐ ┌────▼───┐ ┌─▼────┐ ┌─▼─────┐ ┌──▼───┐ ┌────▼────┐
   │ detect │ │install │ │ apps │ │tweaks │ │icons │ │ desktop │
   └────────┘ │   er   │ └──┬───┘ │       │ │      │ │  entry  │
              │ network│    │     │       │ └──────┘ └─────────┘
              │launcher│    │     │       │
              └────────┘    │     └───────┘
                            │
                  ┌─────────▼────────────┐
                  │   waydroid binary    │
                  │   (sistem komutu)    │
                  └──────────────────────┘
```

### Modül sorumlulukları

| Modül | Sorumluluk |
|---|---|
| `config.py` | `~/.config/waydroid-native/config.toml` yükle/yaz |
| `privilege.py` | `pkexec` / `sudo` otomatik seçimi ve komut sarmalama |
| `waydroid/detect.py` | Binary, binder, container, session durumu |
| `waydroid/installer.py` | `pacman` + `waydroid init` + servis enable |
| `waydroid/network.py` | Tanı + iptables/ufw/firewalld/DNS onarımı |
| `waydroid/apps.py` | `waydroid app list` parse + arama |
| `waydroid/icons.py` | APK + `aapt2` ile ikon çıkarma |
| `waydroid/tweaks.py` | multi_windows, IME, feed propları |
| `waydroid/launcher.py` | mw + cage başlatma yolları |
| `desktop/entry.py` | `.desktop` üretici (StartupWMClass dahil) |
| `ui/*` | PyQt6 sayfaları (status, install, add_app, settings) |

---

## 🩹 Sorun Giderme

### `waydroid app list` boş dönüyor
İlk açılışta Android boot süreci 30-60 sn sürebilir. GUI'de "Listeyi Yenile"yi 1 dakika sonra tekrar deneyin, ya da:
```bash
waydroid session start
```

### İkon yok / generic Android ikon görünüyor
`aapt2` kurulu mu?
```bash
sudo pacman -S android-tools
waydroid-native remove <pkg>
waydroid-native add <Ad>     # tekrar ekle, ikon çıkarılır
```

### Pencere boyutlandırılmıyor
`multi_windows` propu ayarlandı mı?
```bash
waydroid-native tweaks mw-on
sudo systemctl restart waydroid-container.service
waydroid session start
```

### Klavye hâlâ açılıyor
```bash
waydroid-native tweaks ime-off
# Container'ı yeniden başlatmak gerekebilir:
sudo systemctl restart waydroid-container.service
```

### İnternet hâlâ yok
```bash
waydroid-native doctor                   # tanıyı gör
waydroid-native doctor --fix             # otomatik onar
ip a show waydroid0                      # arayüz var mı?
```
Docker / Podman / VPN köprüleriyle çakışma olabilir; `iptables -L FORWARD` çıktısını inceleyin.

### "binder modülü algılanamadı"
- CachyOS kullanıyorsanız: `lsmod | grep binder` boş ise `modprobe binder_linux` deneyin.
- Vanilla Arch'ta: `paru -S binder_linux-dkms` veya `linux-zen` çekirdeği.

---

## 🗺️ Yol haritası

- [ ] Fedora / Ubuntu paket yöneticileri için installer adaptörü
- [ ] KWin pencere kuralları otomatik üretimi (boyut/konum hatırlama)
- [ ] Sistem tepsisi entegrasyonu (session aç/kapa hızlı kısayol)
- [ ] APK kurulum sihirbazı (drag-n-drop)
- [ ] Türkçe + İngilizce GUI çevirisi (Qt Linguist)

---

## 🤝 Katkı

PR'lar ve issue'lar memnuniyetle karşılanır. Kod tarzı için:
- `ruff format` (varsayılan ayarlar)
- Type hint'leri zorunlu, `from __future__ import annotations` kullanılıyor
- Dış komutlar daima `subprocess.run(check=False)` ve uygun `timeout` ile

---

## 📜 Lisans

GPL-3.0-or-later — bkz. [`LICENSE`](LICENSE).

---

## 🙏 Teşekkürler

- [Waydroid](https://waydro.id/) ekibine olağanüstü iş için
- [CachyOS](https://cachyos.org/) ve KDE Plasma topluluklarına

<div align="center">

**Beğendiyseniz ⭐ yıldız vermeyi unutmayın!**

</div>
