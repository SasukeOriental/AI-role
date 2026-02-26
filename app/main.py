import sys
import os

# 将项目根目录添加到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
"""
FastAPI应用入口
"""
from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from models.schemas import (
    ChatRequest,
    ChatResponse,
    CustomerRole,
    RoleInfo
)
from agents.customer_agent import agent
from prompts.customer_roles import get_role_info
from config.settings import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    print("应用启动...")
    yield
    print("应用关闭...")


# 创建FastAPI应用
app = FastAPI(
    title="销售模拟场景 - AI虚拟客户",
    description="基于LangChain/LangGraph和Claude API的销售训练模拟系统",
    version="1.0.0",
    lifespan=lifespan
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "销售模拟场景 - AI虚拟客户",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


@app.get("/roles")
async def get_roles():
    """获取所有可用的客户角色"""
    roles_info = []
    for role in CustomerRole:
        info = get_role_info(role)
        roles_info.append({
            "role": role.value,
            "name": info.name,
            "description": info.description.strip(),
            "core_concern": info.core_concern,
            "communication_style": info.communication_style,
            "decision_tendency": info.decision_tendency
        })
    return {"roles": roles_info}


@app.post("/session/create")
async def create_session(customer_role: CustomerRole = Body(..., embed=True)):
    """创建新会话"""
    try:
        session_id = agent.create_session(customer_role)
        return {
            "success": True,
            "session_id": session_id,
            "customer_role": customer_role,
            "message": "会话创建成功"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建会话失败: {str(e)}")


@app.post("/chat")
async def chat(request: ChatRequest):
    """处理聊天消息"""
    try:
        response = agent.chat(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"聊天处理失败: {str(e)}")


@app.get("/session/{session_id}")
async def get_session(session_id: str):
    """获取会话状态"""
    try:
        state = agent.get_session_state(session_id)
        if state is None:
            raise HTTPException(status_code=404, detail="会话不存在")
        return state
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取会话失败: {str(e)}")


@app.get("/session/{session_id}/history")
async def get_history(session_id: str):
    """获取对话历史"""
    try:
        history = agent.get_conversation_history(session_id)
        return {"session_id": session_id, "history": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取历史失败: {str(e)}")


@app.delete("/session/{session_id}")
async def delete_session(session_id: str):
    """删除会话"""
    try:
        success = agent.delete_session(session_id)
        if not success:
            raise HTTPException(status_code=404, detail="会话不存在")
        return {"success": True, "message": "会话已删除"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除会话失败: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=True
    )
