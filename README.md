# 🤖 Bagetch Scout: FRC 2025 REEFSCAPE

Takımımızın FRC 2025 **REEFSCAPE** sezonu için kullandığı basit scout uygulaması.
Maç sırasında bir robotu izleyip telefondan formu dolduruyorsun; uygulama puanı
otomatik hesaplıyor ve takımları ortalama puana göre sıralıyor.

`Python` `Flask` `SQLite`

## Özellikler
- 📱 Telefonda kullanımı kolay **+ / −** sayaçlı form
- 🧮 REEFSCAPE puan tablosuna göre **canlı puan hesabı**
- 🏆 Ortalama puan, auto/teleop/bitiş, coral ve algae ortalamalarıyla **takım sıralaması**
- 📋 Takım sayfasında maç maç detay, notlar ve hatalı kaydı silme
- 💾 Kurulum gerektirmeyen SQLite veritabanı (ilk açılışta kendisi oluşur)

## Puan tablosu
| | Otonom | Teleop |
|---|---|---|
| Başlangıç bölgesinden çıkma | 3 | – |
| Coral L1 / L2 / L3 / L4 | 3 / 4 / 6 / 7 | 2 / 3 / 4 / 5 |
| Algae Processor | 6 | 6 |
| Algae Net | 4 | 4 |

**Bitiş:** Park 2 · Sığ kafes 6 · Derin kafes 12

## Çalıştırma
```bash
pip install -r requirements.txt
python app.py
```
Tarayıcıda `http://localhost:5000` adresini aç. Aynı Wi-Fi'deki telefonlardan
bilgisayarın IP adresiyle (`http://192.168.x.x:5000`) bağlanabilirsin.

> 💡 İpucu: Her scout bir robotu izlesin; maç bitince formu hemen kaydedin,
> maç numarası bir sonraki maç için otomatik artar.
