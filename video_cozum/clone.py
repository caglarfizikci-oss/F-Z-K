import sys, torch, torchaudio, glob
from TTS.tts.configs.xtts_config import XttsConfig
from TTS.tts.models.xtts import Xtts
torch.set_num_threads(4)
M="xtts_model"
cfg=XttsConfig(); cfg.load_json(f"{M}/config.json")
model=Xtts.init_from_config(cfg); model.load_checkpoint(cfg, checkpoint_dir=M, use_deepspeed=False); model.eval()
refs=sorted(glob.glob("ses/ref*.wav"))
lat,spk=model.get_conditioning_latents(audio_path=refs, gpt_cond_len=30, max_ref_length=60)
SEG=[
 "Bu soruda bir dalganın iki grafiği verilmiş. Bizden dalganın yayılma süratini bulmamız isteniyor.",
 "Önce formülü hatırlayalım. Yayılma sürati, dalga boyunun periyoda bölümüdür. Yani ve eşittir lambda bölü te.",
 "Dalga boyunu uzanım konum grafiğinden okuruz. Dalga sıfırdan başlıyor. Bir tepe ve bir çukur yaparak, yirmi dört santimetrede bir tam dalgayı tamamlıyor. Demek ki dalga boyu yirmi dört santimetre.",
 "Periyodu ise uzanım zaman grafiğinden okuruz. Dalga en tepeden başlıyor, aşağı iniyor, sonra tekrar yükseliyor ve sekizinci saniyede yeniden tepeye ulaşıyor. Yani bir tam titreşim sekiz saniye sürüyor. Periyot sekiz saniye.",
 "Şimdi değerleri formülde yerine yazalım. Ve eşittir yirmi dört bölü sekiz. Buradan ve, saniyede üç santimetre bulunur.",
 "Doğru cevap C seçeneği.",
]
for i,t in enumerate(SEG):
    out=model.inference(t,"tr",lat,spk,temperature=0.6,repetition_penalty=5.0,top_p=0.85,enable_text_splitting=True)
    torchaudio.save(f"klon/seg{i}.wav", torch.tensor(out["wav"]).unsqueeze(0), 24000)
    print("tamam",i,flush=True)
