# Seslendirme metni ve kalem hareketleri (soru görselinin piksel koordinatlarında: soru.png, 1076x1147)
SEG = [
 dict(say="Bu soruda bir dalganın iki grafiği verilmiş. Bizden dalganın yayılma süratini bulmamız isteniyor.",
      acts=[("underline",(345,1038,612,1038))]),
 dict(say="Önce formülü hatırlayalım. Yayılma sürati, dalga boyunun periyoda bölümüdür. Yani v eşittir lamda bölü T.",
      acts=[("write","v = λ / T")]),
 dict(say="Dalga boyunu uzanım konum grafiğinden okuruz. Dalga sıfırdan başlıyor. Bir tepe ve bir çukur yaparak, yirmi dört santimetrede bir tam dalgayı tamamlıyor. Demek ki dalga boyu yirmi dört santimetre.",
      acts=[("trace","G1"),
            ("arrow",(152,560,622,560)),("circle",(640,461,34)),("note",(650,525,"λ = 24 cm")),("write","λ = 24 cm")]),
 dict(say="Periyodu ise uzanım zaman grafiğinden okuruz. Dalga en tepeden başlıyor, aşağı iniyor, sonra tekrar yükseliyor ve sekizinci saniyede yeniden tepeye ulaşıyor. Yani bir tam titreşim sekiz saniye sürüyor. Periyot sekiz saniye.",
      acts=[("trace","G2"),
            ("arrow",(152,915,625,915)),("circle",(625,815,30)),("note",(690,610,"T = 8 s")),("write","T = 8 s")]),
 dict(say="Şimdi değerleri formülde yerine yazalım. v eşittir yirmi dört bölü sekiz. Buradan v, saniyede üç santimetre bulunur.",
      acts=[("write","v = 24 / 8"),("write","v = 3 cm/s"),("box",None)]),
 dict(say="Doğru cevap C seçeneği.",
      acts=[("circle",(530,1097,48))]),
]
