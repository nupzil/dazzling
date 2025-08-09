import logging
from typing import List
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from infrastructure.scheduler.task_definition import TaskDefinition


class SchedulerService:
    """定时任务调度服务"""

    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.tasks: List[TaskDefinition] = []

    def register_task(self, task: TaskDefinition):
        """注册一个任务定义"""
        self.tasks.append(task)

    async def start(self):
        """启动调度器服务"""
        # 配置日志
        logging.getLogger("apscheduler").setLevel(logging.INFO)

        # 注册所有任务到调度器
        for task in self.tasks:
            self.scheduler.add_job(
                func=task.func,
                trigger=task.trigger,
                id=task.id,
                name=task.name,
                max_instances=task.max_instances,
                replace_existing=task.replace_existing,
                misfire_grace_time=task.misfire_grace_time,
                coalesce=task.coalesce,
                args=task.args,
                kwargs=task.kwargs,
            )
            logging.info(f"已注册定时任务: {task.name} (ID: {task.id})")

        # 启动调度器
        self.scheduler.start()
        logging.info("定时任务调度器已启动")

    def pause_task(self, task_id: str):
        self.scheduler.pause_job(job_id=task_id)
        logging.info(f"已暂停任务: {task_id}")

    def resume_task(self, task_id: str):
        self.scheduler.resume_job(job_id=task_id)
        logging.info(f"已恢复任务: {task_id}")

    def remove_task(self, task_id: str):
        self.scheduler.remove_job(job_id=task_id)
        logging.info(f"已移除任务: {task_id}")

    def get_all_tasks(self):
        jobs = self.scheduler.get_jobs()

        tasks = [
            {
                "id": job.id,
                "name": job.name,
                "trigger": str(job.trigger),
                "next_run_time": job.next_run_time.strftime("%Y-%m-%d %H:%M:%S") if job.next_run_time else None,
                "pending": job.pending,
                "max_instances": job.max_instances,
                "is_paused": job.next_run_time is None,
            }
            for job in jobs
        ]

        return tasks

    async def shutdown(self):
        self.scheduler.shutdown()
