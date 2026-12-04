# Kata Bilişim araçları

Kata Bilişim için hazırlanmış küçük teknoloji prototipleri.

## Pazaryeri Yanıt Asistanı (Claude API)

Ürün bilgisi ve müşteri sorusundan incelenebilir bir yanıt taslağı üretir. Asistan, müşteri bilgisi istemez ve taslağın gönderilmeden önce kontrol edilmesi gerektiğini belirtir.

### Yerel çalıştırma

Gereksinim: Python 3.8 veya üzeri; ek paket gerekmez.

PowerShell'de Anthropic Console'dan aldığınız API anahtarını ve kullanmak istediğiniz model kimliğini tanımlayın. Gerçek anahtarınızı GitHub'a, bu dosyaya veya sohbetlere koymayın:

```powershell
$env:ANTHROPIC_API_KEY = "API-ANAHTARINIZ"
$env:ANTHROPIC_MODEL = "MODEL-KIMLIGI"
python app.py
```

Ardından http://127.0.0.1:8000 adresini açın. Ürün karşılaştırma demosu http://127.0.0.1:8000/compare adresindedir.

Ürün bilgisi ve soru Anthropic API'ye gönderilir. Müşteri adı, adresi, telefonu veya sipariş numarası gibi kişisel verileri girmeyin. Taslakları göndermeden önce doğrulayın. API kullanımı ücret doğurabilir; Claude aboneliği ile API faturası ayrıdır.

## Ürün karşılaştırma demosu

index.html dosyasını tarayıcıda açarak örnek teknoloji ürünlerini karşılaştırabilirsiniz. Ürün bilgileri ve fiyatlar yalnızca örnektir; güncel veya gerçek teklif değildir.

## Proje durumu

Başlangıç prototipidir; canlıya alınmamıştır. API anahtarı depoda bulunmaz. Ürün karşılaştırma sayfası çevrimiçi servise bağlanmaz.
