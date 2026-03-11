import streamlit as st
import wave
from mutagen.mp3 import MP3
import tempfile
import os

# Configuração da página
st.set_page_config(page_title="Gerador de Capítulos", page_icon="🎵")

st.title("🎧 Gerador de Capítulos - YouTube")
st.write("Faça o upload das suas músicas e gere os tempos exatos para a descrição do seu vídeo.")

# 1. Componente de Upload de Arquivos
uploaded_files = st.file_uploader(
    "Selecione suas músicas (WAV ou MP3)", 
    type=['wav', 'mp3'], 
    accept_multiple_files=True
)

if uploaded_files:
    # Ordena os arquivos alfabeticamente pelo nome para manter a organização
    sorted_files = sorted(uploaded_files, key=lambda x: x.name)
    
    st.subheader("📋 Músicas Carregadas:")
    for f in sorted_files:
        st.text(f"✔️ {f.name}")
        
    st.divider()

    # 2. Botão para Gerar
    if st.button("Gerar Capítulos", type="primary"):
        timestamps = []
        current_time = 0
        
        with st.spinner('Calculando os tempos...'):
            for f in sorted_files:
                # Salva o arquivo temporariamente na memória para o wave/mutagen conseguir ler
                with tempfile.NamedTemporaryFile(delete=False, suffix=f.name[-4:]) as tmp:
                    tmp.write(f.read())
                    tmp_path = tmp.name
                
                # Descobre a duração
                extensao = os.path.splitext(f.name)[1].lower()
                duration = 0
                
                try:
                    if extensao == '.wav':
                        with wave.open(tmp_path, 'rb') as w:
                            frames = w.getnframes()
                            rate = w.getframerate()
                            duration = frames / float(rate)
                    elif extensao == '.mp3':
                        audio = MP3(tmp_path)
                        duration = audio.info.length
                except Exception as e:
                    st.error(f"Erro ao ler o arquivo {f.name}: {e}")
                
                # Limpa o arquivo temporário
                os.remove(tmp_path)
                
                # Formata o tempo
                minutes, seconds = divmod(int(current_time), 60)
                hours, minutes = divmod(minutes, 60)
                
                if hours > 0:
                    time_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
                else:
                    time_str = f"{minutes:02d}:{seconds:02d}"
                    
                nome_limpo = f.name.replace('.wav', '').replace('.mp3', '')
                timestamps.append(f"{time_str} - {nome_limpo}")
                
                current_time += duration
                
        # 3. Resultado Final e Exportação
        resultado_final = "\n".join(timestamps)
        
        st.subheader("✨ Capítulos Gerados:")
        st.text_area("Copie o texto abaixo para o YouTube:", value=resultado_final, height=250)
        
        # O Streamlit já tem um botão nativo para baixar arquivos TXT
        st.download_button(
            label="💾 Baixar Arquivo TXT",
            data=resultado_final,
            file_name="capitulos_youtube.txt",
            mime="text/plain"
        )
