from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from tempfile import NamedTemporaryFile
from fastapi import Depends
from app.api.deps import verify_token
import shutil
import os

# 1. 引入 FunASR
from funasr import AutoModel

router = APIRouter(dependencies=[Depends(verify_token)], prefix="/audio", tags=["多媒体与语音识别"])

print("🚀 正在将 FunASR 模型装载入内存，请稍候...")
# 2. 【核心点】全局加载模型！
# 这样模型只会在终端敲 `python main.py` 的时候加载一次，常驻内存
asr_model = AutoModel(
    model=os.getenv("BILU_ASR_MODEL", "paraformer-zh"),
    vad_model=os.getenv("BILU_VAD_MODEL", "fsmn-vad"),
    punc_model=os.getenv("BILU_PUNC_MODEL", "ct-punc"),
    disable_update=True # 如果你不想它每次启动都去检查更新，可以解除这行注释
)
print("✅ FunASR 模型装载完毕！")

# 供 record.py 内部调用的纯函数，接收 UploadFile 直接返回识别文本
async def transcribe_upload_file(file: UploadFile) -> str:
    """将上传的音频文件转写为文本，供笔录对话流内部调用"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="未找到上传的文件")

    with NamedTemporaryFile(suffix=os.path.splitext(file.filename)[1], delete=False) as temp:
        temp_file_path = temp.name
    try:
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        res = asr_model.generate(input=temp_file_path)

        if res and len(res) > 0:
            return res[0].get("text", "")
        return ""
    finally:
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)

# 3. 定义返回的契约
class ASRResponse(BaseModel):
    code: int = 200
    message: str = "识别成功"
    text: str

@router.post("/speech-to-text", response_model=ASRResponse, summary="上传语音并转为文字")
async def convert_speech_to_text(file: UploadFile = File(..., description="请上传 .wav 录音文件")):
    return ASRResponse(text=await transcribe_upload_file(file))

