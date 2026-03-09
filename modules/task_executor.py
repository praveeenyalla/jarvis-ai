"""
JARVIS AI - Task Executor
Autonomous task execution and automation
"""
import os
import subprocess
from pathlib import Path
from typing import Dict, Optional, Any

from utils.logger import logger
from config.config import config  

class TaskExecutor:
    """
    Execute tasks and automate operations
    """
    
    def __init__(self, database):
        """Initialize task executor"""
        logger.info("Initializing Task Executor")
        self.database = database
        self.allow_file_ops = config.ALLOW_FILE_OPERATIONS
        self.allow_sys_cmds = config.ALLOW_SYSTEM_COMMANDS
    
    def execute_task(self, task_description: str, task_type: str, 
                     params: Optional[Dict] = None) -> Dict:
        """
        Execute a task
        
        Args:
            task_description: Description of task
            task_type: Type of task (file, system, web, etc.)
            params: Task parameters
            
        Returns:
            Task result dictionary
        """
        logger.info(f"Executing task: {task_description} (type: {task_type})")
        
        # Add task to database
        task_id = self.database.add_task(task_description, metadata={"type": task_type})
        
        try:
            result = None
            
            if task_type == "file_operation":
                result = self._execute_file_operation(params or {})
            elif task_type == "system_command":
                result = self._execute_system_command(params or {})
            elif task_type == "information":
                result = self._get_information(params or {})
            else:
                result = {"error": f"Unknown task type: {task_type}"}
            
            # Update task status
            self.database.update_task(task_id, "completed", str(result))
            
            return {
                "task_id": task_id,
                "status": "completed",
                "result": result
            }
            
        except Exception as e:
            logger.error(f"Task execution error: {e}")
            self.database.update_task(task_id, "failed", str(e))
            
            return {
                "task_id": task_id,
                "status": "failed",
                "error": str(e)
            }
    
    def _execute_file_operation(self, params: Dict) -> Dict:
        """Execute file operations"""
        if not self.allow_file_ops:
            return {"error": "File operations are disabled"}
        
        operation = params.get("operation")
        path = params.get("path")
        
        if not operation or not path:
            return {"error": "Missing operation or path"}
        
        try:
            if operation == "list":
                return self._list_directory(path)
            elif operation == "create_file":
                return self._create_file(path, params.get("content", ""))
            elif operation == "create_folder":
                return self._create_folder(path)
            elif operation == "delete":
                return self._delete_path(path)
            elif operation == "info":
                return self._get_file_info(path)
            else:
                return {"error": f"Unknown file operation: {operation}"}
                
        except Exception as e:
            return {"error": str(e)}
    
    def _list_directory(self, path: str) -> Dict:
        """List directory contents"""
        dir_path = Path(path)
        
        if not dir_path.exists():
            return {"error": f"Path does not exist: {path}"}
        
        if not dir_path.is_dir():
            return {"error": f"Path is not a directory: {path}"}
        
        items = []
        for item in dir_path.iterdir():
            items.append({
                "name": item.name,
                "type": "directory" if item.is_dir() else "file",
                "size": item.stat().st_size if item.is_file() else None
            })
        
        return {
            "path": str(dir_path),
            "items": items,
            "count": len(items)
        }
    
    def _create_file(self, path: str, content: str) -> Dict:
        """Create a file"""
        file_path = Path(path)
        
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding='utf-8')
        
        return {
            "created": str(file_path),
            "size": len(content)
        }
    
    def _create_folder(self, path: str) -> Dict:
        """Create a folder"""
        folder_path = Path(path)
        folder_path.mkdir(parents=True, exist_ok=True)
        
        return {"created": str(folder_path)}
    
    def _delete_path(self, path: str) -> Dict:
        """Delete file or folder"""
        target_path = Path(path)
        
        if not target_path.exists():
            return {"error": f"Path does not exist: {path}"}
        
        if target_path.is_file():
            target_path.unlink()
        else:
            import shutil
            shutil.rmtree(target_path)
        
        return {"deleted": str(target_path)}
    
    def _get_file_info(self, path: str) -> Dict:
        """Get file/folder information"""
        target_path = Path(path)
        
        if not target_path.exists():
            return {"error": f"Path does not exist: {path}"}
        
        stats = target_path.stat()
        
        return {
            "path": str(target_path),
            "type": "directory" if target_path.is_dir() else "file",
            "size": stats.st_size,
            "created": stats.st_ctime,
            "modified": stats.st_mtime
        }
    
    def _execute_system_command(self, params: Dict) -> Dict:
        """Execute system commands"""
        if not self.allow_sys_cmds:
            return {"error": "System commands are disabled for security"}
        
        command = params.get("command")
        if not command:
            return {"error": "No command specified"}
        
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=config.TASK_TIMEOUT
            )
            
            return {
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _get_information(self, params: Dict) -> Dict:
        """Get system information"""
        info_type = params.get("type")
        
        if info_type == "time":
            from datetime import datetime
            now = datetime.now()
            return {
                "time": now.strftime("%H:%M:%S"),
                "date": now.strftime("%Y-%m-%d"),
                "datetime": now.isoformat()
            }
        elif info_type == "system":
            import platform
            return {
                "platform": platform.system(),
                "platform_version": platform.version(),
                "architecture": platform.machine(),
                "python_version": platform.python_version()
            }
        else:
            return {"error": f"Unknown info type: {info_type}"}
