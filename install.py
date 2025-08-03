#!/usr/bin/env python3
"""
Script de instalação para YouTube Downloader API
Detecta o sistema operacional, instala dependências e configura FFmpeg
"""

import os
import sys
import platform
import subprocess
import urllib.request
import zipfile
import tarfile
import shutil
from pathlib import Path

class Colors:
    """Cores para output no terminal"""
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_status(message, color=Colors.GREEN):
    """Imprime mensagem com cor"""
    print(f"{color}{message}{Colors.END}")

def print_error(message):
    """Imprime mensagem de erro"""
    print(f"{Colors.RED}❌ {message}{Colors.END}")

def print_success(message):
    """Imprime mensagem de sucesso"""
    print(f"{Colors.GREEN}✅ {message}{Colors.END}")

def print_info(message):
    """Imprime mensagem informativa"""
    print(f"{Colors.BLUE}ℹ️ {message}{Colors.END}")

def print_warning(message):
    """Imprime mensagem de aviso"""
    print(f"{Colors.YELLOW}⚠️ {message}{Colors.END}")

def detect_os():
    """Detecta o sistema operacional"""
    system = platform.system().lower()
    if system == "windows":
        return "windows"
    elif system == "darwin":
        return "macos"
    elif system == "linux":
        return "linux"
    else:
        return "unknown"

def detect_architecture():
    """Detecta a arquitetura do sistema"""
    import platform
    
    # Obtém informações da arquitetura
    arch = platform.architecture()[0]
    machine = platform.machine().lower()
    
    # Determina o tipo de arquitetura
    if 'arm' in machine:
        if arch == '64bit':
            return 'arm64'
        else:
            return 'arm32'
    elif arch == '64bit':
        return 'x64'
    else:
        return 'x86'

def check_python_version():
    """Verifica se a versão do Python é compatível"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print_error("Python 3.8 ou superior é necessário")
        return False
    print_success(f"Python {version.major}.{version.minor}.{version.micro} detectado")
    return True

def create_virtual_environment():
    """Cria um ambiente virtual Python"""
    try:
        print_info("Criando ambiente virtual...")
        
        # Verifica se o venv já existe
        venv_path = Path("venv")
        if venv_path.exists():
            print_info("Ambiente virtual já existe")
            return True
        
        # Cria o ambiente virtual
        subprocess.check_call([sys.executable, "-m", "venv", "venv"])
        print_success("Ambiente virtual criado com sucesso")
        return True
        
    except subprocess.CalledProcessError as e:
        print_error(f"Erro ao criar ambiente virtual: {e}")
        return False

def get_venv_python():
    """Retorna o caminho do Python do ambiente virtual"""
    if platform.system().lower() == "windows":
        return Path("venv/Scripts/python.exe")
    else:
        return Path("venv/bin/python")

def install_pip_requirements():
    """Instala as dependências do requirements.txt no ambiente virtual"""
    try:
        print_info("Instalando dependências Python no ambiente virtual...")
        
        # Obtém o Python do ambiente virtual
        venv_python = get_venv_python()
        
        if not venv_python.exists():
            print_error("Ambiente virtual não encontrado")
            return False
        
        # Instala as dependências no ambiente virtual
        subprocess.check_call([str(venv_python), "-m", "pip", "install", "-r", "requirements.txt"])
        print_success("Dependências Python instaladas com sucesso no ambiente virtual")
        return True
        
    except subprocess.CalledProcessError as e:
        print_error(f"Erro ao instalar dependências: {e}")
        return False

def download_ffmpeg_windows():
    """Baixa e instala FFmpeg no Windows"""
    try:
        print_info("Baixando FFmpeg para Windows...")
        
        # Verifica a arquitetura do sistema
        architecture = detect_architecture()
        
        print_info(f"Arquitetura detectada: {architecture}")
        
        # URL do FFmpeg para Windows baseada na arquitetura
        if architecture == 'arm64':
            ffmpeg_url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
            print_info("Baixando versão 64-bit do FFmpeg (compatibilidade ARM64)")
        elif architecture == 'arm32':
            ffmpeg_url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win32-gpl.zip"
            print_info("Baixando versão 32-bit do FFmpeg (compatibilidade ARM)")
        elif architecture == 'x64':
            ffmpeg_url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
            print_info("Baixando versão 64-bit do FFmpeg")
        else:  # x86
            ffmpeg_url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win32-gpl.zip"
            print_info("Baixando versão 32-bit do FFmpeg")
        
        ffmpeg_zip = "ffmpeg-windows.zip"
        
        # Baixa o arquivo
        urllib.request.urlretrieve(ffmpeg_url, ffmpeg_zip)
        print_success("FFmpeg baixado com sucesso")
        
        # Extrai o arquivo
        print_info("Extraindo FFmpeg...")
        with zipfile.ZipFile(ffmpeg_zip, 'r') as zip_ref:
            zip_ref.extractall("ffmpeg-temp")
        
        # Move os arquivos para o diretório correto
        ffmpeg_dir = Path("ffmpeg")
        if ffmpeg_dir.exists():
            shutil.rmtree(ffmpeg_dir)
        
        # Encontra o diretório extraído
        extracted_dirs = [d for d in Path("ffmpeg-temp").iterdir() if d.is_dir()]
        if extracted_dirs:
            shutil.move(str(extracted_dirs[0]), "ffmpeg")
        
        # Remove arquivos temporários
        os.remove(ffmpeg_zip)
        shutil.rmtree("ffmpeg-temp")
        
        # Adiciona FFmpeg ao PATH
        print_info("Adicionando FFmpeg ao PATH...")
        add_ffmpeg_to_path()
        
        print_success("FFmpeg instalado no Windows")
        return True
        
    except Exception as e:
        print_error(f"Erro ao instalar FFmpeg no Windows: {e}")
        return False

def add_ffmpeg_to_path():
    """Adiciona FFmpeg ao PATH do Windows"""
    try:
        import winreg
        
        # Caminho para o diretório do FFmpeg
        ffmpeg_path = str(Path.cwd() / "ffmpeg" / "bin")
        
        # Abre a chave do registro para o PATH do usuário
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0, winreg.KEY_READ | winreg.KEY_WRITE)
        
        try:
            # Lê o PATH atual
            current_path = winreg.QueryValueEx(key, "Path")[0]
        except FileNotFoundError:
            current_path = ""
        
        # Verifica se o FFmpeg já está no PATH
        if ffmpeg_path not in current_path:
            # Adiciona o FFmpeg ao PATH
            new_path = current_path + ";" + ffmpeg_path if current_path else ffmpeg_path
            winreg.SetValueEx(key, "Path", 0, winreg.REG_EXPAND_SZ, new_path)
            
            # Notifica o sistema sobre a mudança
            import ctypes
            ctypes.windll.user32.SendMessageW(0xFFFF, 0x001A, 0, 0)
            
            print_success("FFmpeg adicionado ao PATH")
        else:
            print_info("FFmpeg já está no PATH")
        
        winreg.CloseKey(key)
        
    except Exception as e:
        print_warning(f"Não foi possível adicionar FFmpeg ao PATH automaticamente: {e}")
        print_info("Para usar o FFmpeg, adicione manualmente ao PATH:")
        print_info(f"  {ffmpeg_path}")
        print_info("Ou execute o script de inicialização que configura o PATH temporariamente")

def install_ffmpeg_macos():
    """Instala FFmpeg no macOS usando Homebrew"""
    try:
        print_info("Instalando FFmpeg no macOS...")
        
        # Detecta a arquitetura para macOS
        architecture = detect_architecture()
        print_info(f"Arquitetura macOS: {architecture}")
        
        # Verifica se o Homebrew está instalado
        try:
            subprocess.run(["brew", "--version"], check=True, capture_output=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            print_info("Homebrew não encontrado. Instalando...")
            install_script = '/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
            subprocess.run(install_script, shell=True, check=True)
        
        # Instala FFmpeg
        subprocess.run(["brew", "install", "ffmpeg"], check=True)
        
        if architecture == 'arm64':
            print_success("FFmpeg instalado no macOS (Apple Silicon)")
        else:
            print_success("FFmpeg instalado no macOS (Intel)")
        return True
        
    except subprocess.CalledProcessError as e:
        print_error(f"Erro ao instalar FFmpeg no macOS: {e}")
        return False

def install_ffmpeg_linux():
    """Instala FFmpeg no Linux"""
    try:
        print_info("Instalando FFmpeg no Linux...")
        
        # Detecta a arquitetura para Linux
        architecture = detect_architecture()
        print_info(f"Arquitetura Linux: {architecture}")
        
        # Detecta a distribuição
        if os.path.exists("/etc/debian_version"):
            # Ubuntu/Debian
            subprocess.run(["sudo", "apt", "update"], check=True)
            subprocess.run(["sudo", "apt", "install", "-y", "ffmpeg"], check=True)
        elif os.path.exists("/etc/redhat-release"):
            # CentOS/RHEL/Fedora
            subprocess.run(["sudo", "yum", "install", "-y", "ffmpeg"], check=True)
        else:
            # Tenta com apt primeiro
            try:
                subprocess.run(["sudo", "apt", "update"], check=True)
                subprocess.run(["sudo", "apt", "install", "-y", "ffmpeg"], check=True)
            except subprocess.CalledProcessError:
                # Tenta com yum
                subprocess.run(["sudo", "yum", "install", "-y", "ffmpeg"], check=True)
        
        if architecture == 'arm64':
            print_success("FFmpeg instalado no Linux (ARM64)")
        elif architecture == 'arm32':
            print_success("FFmpeg instalado no Linux (ARM32)")
        elif architecture == 'x64':
            print_success("FFmpeg instalado no Linux (x64)")
        else:
            print_success("FFmpeg instalado no Linux (x86)")
        return True
        
    except subprocess.CalledProcessError as e:
        print_error(f"Erro ao instalar FFmpeg no Linux: {e}")
        return False

def verify_ffmpeg():
    """Verifica se o FFmpeg está funcionando"""
    try:
        # Tenta verificar o FFmpeg no PATH
        result = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True)
        if result.returncode == 0:
            print_success("FFmpeg verificado com sucesso")
            return True
        else:
            print_error("FFmpeg não está funcionando corretamente")
            return False
    except FileNotFoundError:
        # No Windows, tenta verificar no diretório local
        if platform.system().lower() == "windows":
            ffmpeg_path = Path("ffmpeg/bin/ffmpeg.exe")
            if ffmpeg_path.exists():
                try:
                    result = subprocess.run([str(ffmpeg_path), "-version"], capture_output=True, text=True)
                    if result.returncode == 0:
                        print_success("FFmpeg encontrado no diretório local")
                        print_info("Use start.bat para iniciar com FFmpeg configurado")
                        return True
                except Exception:
                    pass
        
        print_error("FFmpeg não encontrado no PATH")
        print_info("No Windows, use start.bat para configurar o FFmpeg automaticamente")
        return False

def create_startup_script():
    """Cria script de inicialização"""
    try:
        if platform.system().lower() == "windows":
            # Script batch para Windows
            script_content = """@echo off
echo 🚀 Iniciando YouTube Downloader API...

REM Configura o PATH temporariamente para incluir FFmpeg
if exist "ffmpeg\\bin" (
    set "PATH=%CD%\\ffmpeg\\bin;%PATH%"
    echo ✅ FFmpeg configurado no PATH
) else (
    echo ⚠️ FFmpeg não encontrado. Verifique se foi instalado corretamente.
)

REM Ativa o ambiente virtual
if exist "venv\\Scripts\\activate.bat" (
    call venv\\Scripts\\activate.bat
    echo ✅ Ambiente virtual ativado
) else (
    echo ⚠️ Ambiente virtual não encontrado. Execute install.py primeiro.
    pause
    exit /b 1
)

REM Inicia a aplicação
python run.py
pause
"""
            with open("start.bat", "w", encoding="utf-8") as f:
                f.write(script_content)
            print_success("Script de inicialização criado: start.bat")
        else:
            # Script bash para Unix
            script_content = """#!/bin/bash
echo "🚀 Iniciando YouTube Downloader API..."

# Ativa o ambiente virtual
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    echo "✅ Ambiente virtual ativado"
else
    echo "⚠️ Ambiente virtual não encontrado. Execute install.py primeiro."
    exit 1
fi

# Inicia a aplicação
python run.py
"""
            with open("start.sh", "w") as f:
                f.write(script_content)
            os.chmod("start.sh", 0o755)
            print_success("Script de inicialização criado: start.sh")
        
        return True
    except Exception as e:
        print_error(f"Erro ao criar script de inicialização: {e}")
        return False

def main():
    """Função principal do instalador"""
    print(f"{Colors.BOLD}{Colors.PURPLE}")
    print("=" * 60)
    print("🚀 INSTALADOR YOUTUBE DOWNLOADER API")
    print("=" * 60)
    print(f"{Colors.END}")
    
    # Detecta o sistema operacional e arquitetura
    os_type = detect_os()
    architecture = detect_architecture()
    print_info(f"Sistema operacional detectado: {os_type}")
    print_info(f"Arquitetura detectada: {architecture}")
    
    # Verifica versão do Python
    if not check_python_version():
        return False
    
    # Cria ambiente virtual
    if not create_virtual_environment():
        return False
    
    # Instala dependências Python no ambiente virtual
    if not install_pip_requirements():
        return False
    
    # Instala FFmpeg baseado no SO
    ffmpeg_installed = False
    if os_type == "windows":
        ffmpeg_installed = download_ffmpeg_windows()
    elif os_type == "macos":
        ffmpeg_installed = install_ffmpeg_macos()
    elif os_type == "linux":
        ffmpeg_installed = install_ffmpeg_linux()
    else:
        print_warning("Sistema operacional não suportado. Instale o FFmpeg manualmente.")
    
    # Verifica se o FFmpeg está funcionando
    if ffmpeg_installed:
        if not verify_ffmpeg():
            print_warning("FFmpeg pode não estar funcionando corretamente")
    
    # Cria script de inicialização
    create_startup_script()
    
    print(f"\n{Colors.BOLD}{Colors.GREEN}")
    print("=" * 60)
    print("✅ INSTALAÇÃO CONCLUÍDA!")
    print("=" * 60)
    print(f"{Colors.END}")
    
    print_info("Para iniciar o serviço:")
    if os_type == "windows":
        print("  1. Execute: start.bat")
        print("  2. Ou execute: python run.py")
    else:
        print("  1. Execute: ./start.sh")
        print("  2. Ou execute: python3 run.py")
    
    print_info("A API estará disponível em: http://localhost:8000")
    print_info("Documentação: http://localhost:8000/documentacao")
    
    print(f"\n{Colors.CYAN}🎉 Tudo pronto! Divirta-se baixando vídeos! 🎉{Colors.END}")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        if success:
            sys.exit(0)
        else:
            sys.exit(1)
    except KeyboardInterrupt:
        print_error("\nInstalação cancelada pelo usuário")
        sys.exit(1)
    except Exception as e:
        print_error(f"Erro inesperado: {e}")
        sys.exit(1) 