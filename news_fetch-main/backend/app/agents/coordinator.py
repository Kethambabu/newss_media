"""
Coordinator Agent
Orchestrates multiple specialized agents for task completion using AutoGen framework
Enhanced with workflows, caching, and monitoring
"""

from typing import Dict, Any, List, Optional, Callable
from app.agents.base_agent import BaseAgent
from app.utils.logger import get_logger
from app.agents.workflows import WorkflowDefinitions
from datetime import datetime, timedelta
import hashlib
import json
import asyncio
from concurrent.futures import ThreadPoolExecutor, as_completed

logger = get_logger("coordinator")

# AutoGen imports for group chat
try:
    from autogen import GroupChat, GroupChatManager
    AUTOGEN_AVAILABLE = True
except ImportError:
    AUTOGEN_AVAILABLE = False
    logger.warning("AutoGen GroupChat not available - using fallback orchestration")


class CoordinatorAgent(BaseAgent):
    """Coordinator agent for orchestrating other agents"""
    
    def __init__(self):
        """Initialize coordinator agent"""
        super().__init__(
            name="Coordinator",
            role="coordinator",
            agent_type="general",
            max_retries=3
        )
        self.registered_agents: Dict[str, BaseAgent] = {}
        self.executor = ThreadPoolExecutor(max_workers=10)
        self.group_chat_manager = None
        self.group_chat = None
        
        # Result caching
        self.result_cache: Dict[str, Dict[str, Any]] = {}
        self.cache_ttl = timedelta(hours=1)  # Cache TTL: 1 hour
        
        # Monitoring and metrics
        self.metrics = {
            "total_tasks": 0,
            "successful_tasks": 0,
            "failed_tasks": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "workflows_executed": 0,
            "agent_usage": {}  # agent_id -> count
        }
        
        # Workflow definitions
        self.workflows = WorkflowDefinitions()
    
    def register_agent(self, agent: BaseAgent, agent_id: str):
        """
        Register an agent with the coordinator
        
        Args:
            agent: Agent instance
            agent_id: Unique identifier for the agent
        """
        if not agent._initialized:
            logger.warning(f"Agent {agent_id} not initialized, initializing now...")
            if not agent.initialize():
                logger.error(f"Failed to initialize agent {agent_id}")
                return
        
        self.registered_agents[agent_id] = agent
        logger.info(f"Registered agent: {agent_id} ({agent.name})")
    
    def register_agents(self, agents: Dict[str, BaseAgent]):
        """
        Register multiple agents at once
        
        Args:
            agents: Dictionary of agent_id -> agent
        """
        for agent_id, agent in agents.items():
            self.register_agent(agent, agent_id)
    
    def delegate_task(
        self,
        agent_id: str,
        task: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Optional[str]:
        """
        Delegate a task to a specific agent using AutoGen
        
        Args:
            agent_id: ID of the agent to delegate to
            task: Task description
            context: Optional context
        
        Returns:
            Agent response or None if failed
        """
        if agent_id not in self.registered_agents:
            logger.error(f"Agent {agent_id} not registered")
            return None
        
        agent = self.registered_agents[agent_id]
        logger.info(f"Delegating task to {agent_id} via AutoGen: {task[:100]}...")
        
        try:
            self.metrics["total_tasks"] += 1
            if agent_id not in self.metrics["agent_usage"]:
                self.metrics["agent_usage"][agent_id] = 0
            self.metrics["agent_usage"][agent_id] += 1
            
            # Use AutoGen process method (which uses AutoGen communication)
            response = agent.process(task, context)
            logger.info(f"Agent {agent_id} completed task via AutoGen")
            self.metrics["successful_tasks"] += 1
            return response
        except Exception as e:
            logger.error(f"Agent {agent_id} failed: {e}")
            self.metrics["failed_tasks"] += 1
            return None
    
    def delegate_via_autogen(
        self,
        agent_id: str,
        message: str
    ) -> Optional[str]:
        """
        Delegate task using direct AutoGen agent-to-agent communication
        
        Args:
            agent_id: ID of the agent to delegate to
            message: Message to send
        
        Returns:
            Agent response or None if failed
        """
        if agent_id not in self.registered_agents:
            logger.error(f"Agent {agent_id} not registered")
            return None
        
        target_agent = self.registered_agents[agent_id]
        
        if not self._initialized:
            logger.warning("Coordinator not initialized, initializing now...")
            if not self.initialize():
                logger.error("Failed to initialize coordinator")
                return None
        
        try:
            # Use coordinator's AutoGen agent to communicate with target agent
            response = self.communicate_with_agent(target_agent, message)
            logger.info(f"AutoGen communication with {agent_id} completed")
            return response
        except Exception as e:
            logger.error(f"AutoGen communication with {agent_id} failed: {e}")
            return None
    
    def delegate_parallel(
        self,
        tasks: Dict[str, Dict[str, Any]]
    ) -> Dict[str, Optional[str]]:
        """
        Delegate multiple tasks to agents in parallel using AutoGen
        
        Args:
            tasks: Dictionary of agent_id -> {task, context}
        
        Returns:
            Dictionary of agent_id -> response
        """
        logger.info(f"Delegating {len(tasks)} tasks in parallel via AutoGen")
        
        results = {}
        futures = {}
        
        # Submit all tasks using AutoGen process method
        for agent_id, task_info in tasks.items():
            if agent_id not in self.registered_agents:
                logger.warning(f"Agent {agent_id} not registered, skipping")
                results[agent_id] = None
                continue
            
            agent = self.registered_agents[agent_id]
            task = task_info.get("task", "")
            context = task_info.get("context")
            
            # Use AutoGen process method in parallel
            future = self.executor.submit(agent.process, task, context)
            futures[future] = agent_id
        
        # Collect results
        for future in as_completed(futures):
            agent_id = futures[future]
            try:
                result = future.result()
                results[agent_id] = result
                logger.debug(f"Agent {agent_id} completed via AutoGen")
            except Exception as e:
                logger.error(f"Agent {agent_id} failed: {e}")
                results[agent_id] = None
        
        logger.info(f"Completed {len(results)} parallel tasks via AutoGen")
        return results
    
    def create_group_chat(
        self,
        agent_ids: List[str],
        message: str,
        max_round: int = 10
    ) -> Optional[Dict[str, Any]]:
        """
        Create a group chat with multiple agents using AutoGen GroupChat
        
        Args:
            agent_ids: List of agent IDs to include in group chat
            message: Initial message to start the conversation
            max_round: Maximum number of conversation rounds
        
        Returns:
            Group chat result or None if failed
        """
        if not AUTOGEN_AVAILABLE:
            logger.error("AutoGen GroupChat not available")
            return None
        
        # Get AutoGen agents
        autogen_agents = []
        for agent_id in agent_ids:
            if agent_id not in self.registered_agents:
                logger.warning(f"Agent {agent_id} not registered, skipping")
                continue
            
            agent = self.registered_agents[agent_id]
            if not agent._initialized:
                logger.warning(f"Agent {agent_id} not initialized, initializing...")
                if not agent.initialize():
                    continue
            
            autogen_agents.append(agent.agent)
        
        if len(autogen_agents) < 2:
            logger.error("Need at least 2 agents for group chat")
            return None
        
        try:
            # Create group chat
            group_chat = GroupChat(
                agents=autogen_agents,
                messages=[],
                max_round=max_round,
                speaker_selection_method="round_robin"  # or "auto" for LLM-based selection
            )
            
            # Create group chat manager
            manager = GroupChatManager(
                groupchat=group_chat,
                llm_config=self.config["llm_config"]
            )
            
            # Initiate group chat
            chat_result = manager.initiate_chat(
                message=message,
                silent=True
            )
            
            # Extract messages from group chat
            messages = []
            if hasattr(group_chat, 'messages'):
                for msg in group_chat.messages:
                    if isinstance(msg, dict):
                        messages.append({
                            "role": msg.get("role"),
                            "content": msg.get("content"),
                            "name": msg.get("name")
                        })
                    elif hasattr(msg, 'content'):
                        messages.append({
                            "role": getattr(msg, 'role', 'unknown'),
                            "content": msg.content,
                            "name": getattr(msg, 'name', 'unknown')
                        })
            
            logger.info(f"Group chat completed with {len(autogen_agents)} agents")
            
            return {
                "messages": messages,
                "participants": agent_ids,
                "rounds": len(messages)
            }
            
        except Exception as e:
            logger.error(f"Group chat failed: {e}")
            return None
    
    def orchestrate_workflow(
        self,
        workflow: List[Dict[str, Any]],
        use_group_chat: bool = False
    ) -> Dict[str, Any]:
        """
        Orchestrate a multi-step workflow using AutoGen
        
        Args:
            workflow: List of workflow steps, each with:
                - step_id: Unique step identifier
                - agent_id: Agent to use
                - task: Task description
                - context: Optional context
                - depends_on: List of step_ids this step depends on (optional)
            use_group_chat: If True, use AutoGen GroupChat for dependent steps
        
        Returns:
            Dictionary of step_id -> result
        """
        logger.info(f"Orchestrating workflow with {len(workflow)} steps via AutoGen")
        
        results = {}
        completed_steps = set()
        
        # Process workflow steps in dependency order
        while len(completed_steps) < len(workflow):
            # Find steps ready to execute (dependencies satisfied)
            ready_steps = []
            for step in workflow:
                step_id = step["step_id"]
                if step_id in completed_steps:
                    continue
                
                depends_on = step.get("depends_on", [])
                if all(dep in completed_steps for dep in depends_on):
                    ready_steps.append(step)
            
            if not ready_steps:
                logger.error("Workflow deadlock: no steps ready to execute")
                break
            
            # If use_group_chat and multiple ready steps with dependencies, use group chat
            if use_group_chat and len(ready_steps) > 1 and any(step.get("depends_on") for step in ready_steps):
                # Use AutoGen GroupChat for collaborative execution
                agent_ids = [step["agent_id"] for step in ready_steps]
                combined_task = "\n\n".join([
                    f"Agent {step['agent_id']}: {step['task']}"
                    for step in ready_steps
                ])
                
                group_result = self.create_group_chat(
                    agent_ids=agent_ids,
                    message=combined_task,
                    max_round=5
                )
                
                if group_result:
                    # Distribute results (simplified - in practice, parse group chat messages)
                    for step in ready_steps:
                        step_id = step["step_id"]
                        results[step_id] = group_result.get("messages", [])
                        completed_steps.add(step_id)
                    continue
            
            # Execute ready steps in parallel using AutoGen
            tasks = {}
            for step in ready_steps:
                agent_id = step["agent_id"]
                task = step["task"]
                context = step.get("context")
                
                # Add previous results to context
                if context is None:
                    context = {}
                
                # Add dependent step results - agents can reference each other's work
                for dep_id in step.get("depends_on", []):
                    if dep_id in results:
                        # Format previous agent's result for context
                        dep_result = results[dep_id]
                        if isinstance(dep_result, str):
                            context[f"previous_result_{dep_id}"] = dep_result
                        else:
                            context[f"previous_result_{dep_id}"] = str(dep_result)
                
                tasks[agent_id] = {"task": task, "context": context}
            
            # Execute in parallel using AutoGen
            step_results = self.delegate_parallel(tasks)
            
            # Store results
            for step in ready_steps:
                step_id = step["step_id"]
                agent_id = step["agent_id"]
                results[step_id] = step_results.get(agent_id)
                completed_steps.add(step_id)
                logger.info(f"Completed workflow step: {step_id} via AutoGen")
        
        logger.info(f"Workflow completed: {len(results)}/{len(workflow)} steps via AutoGen")
        return results
    
    def aggregate_results(
        self,
        results: Dict[str, Any],
        aggregation_strategy: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """
        Aggregate results from multiple agents
        
        Args:
            results: Dictionary of agent_id -> result
            aggregation_strategy: Custom aggregation function (optional)
        
        Returns:
            Aggregated result dictionary
        """
        if aggregation_strategy:
            return aggregation_strategy(results)
        
        # Default aggregation: combine all results
        aggregated = {
            "success": all(r is not None for r in results.values()),
            "results": results,
            "count": len(results),
            "success_count": sum(1 for r in results.values() if r is not None)
        }
        
        return aggregated
    
    def get_registered_agents(self) -> List[str]:
        """Get list of registered agent IDs"""
        return list(self.registered_agents.keys())
    
    def get_agent_status(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """
        Get status of a registered agent
        
        Args:
            agent_id: Agent identifier
        
        Returns:
            Agent status or None if not found
        """
        if agent_id not in self.registered_agents:
            return None
        
        agent = self.registered_agents[agent_id]
        return agent.get_status()
    
    def process_new_article(
        self,
        article: Dict[str, Any],
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """
        Process a new article through the complete analysis workflow
        
        Args:
            article: Article dictionary
            use_cache: Whether to use cached results
        
        Returns:
            Complete analysis results
        """
        logger.info(f"Processing new article: {article.get('title', 'Unknown')[:50]}")
        self.metrics["workflows_executed"] += 1
        
        # Check cache
        cache_key = self._generate_cache_key("new_article", article)
        if use_cache and cache_key in self.result_cache:
            cached = self.result_cache[cache_key]
            if datetime.utcnow() - cached["timestamp"] < self.cache_ttl:
                logger.info("Using cached result for article processing")
                self.metrics["cache_hits"] += 1
                return cached["result"]
        
        self.metrics["cache_misses"] += 1
        
        # Get workflow steps
        workflow = self.workflows.new_article_processing_workflow(article)
        
        # Execute workflow
        results = self.orchestrate_workflow(workflow, use_group_chat=False)
        
        # Aggregate results
        aggregated = self._aggregate_article_results(results, article)
        
        # Cache result
        if use_cache:
            self.result_cache[cache_key] = {
                "result": aggregated,
                "timestamp": datetime.utcnow()
            }
        
        logger.info(f"Article processing complete: {aggregated.get('success', False)}")
        return aggregated
    
    def process_verification_request(
        self,
        input_type: str,
        input_content: str,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """
        Process a user verification request
        
        Args:
            input_type: "url" or "text"
            input_content: URL or text content
            use_cache: Whether to use cached results
        
        Returns:
            Verification results
        """
        logger.info(f"Processing verification request: {input_type}")
        self.metrics["workflows_executed"] += 1
        
        # Check cache
        cache_key = self._generate_cache_key("verification", {
            "type": input_type,
            "content": input_content[:100]  # Use first 100 chars for cache key
        })
        if use_cache and cache_key in self.result_cache:
            cached = self.result_cache[cache_key]
            if datetime.utcnow() - cached["timestamp"] < self.cache_ttl:
                logger.info("Using cached result for verification")
                self.metrics["cache_hits"] += 1
                return cached["result"]
        
        self.metrics["cache_misses"] += 1
        
        # Get workflow steps
        workflow = self.workflows.user_verification_request_workflow(
            input_type, input_content
        )
        
        # Execute workflow
        results = self.orchestrate_workflow(workflow, use_group_chat=False)
        
        # Aggregate results
        aggregated = self._aggregate_verification_results(results)
        
        # Cache result
        if use_cache:
            self.result_cache[cache_key] = {
                "result": aggregated,
                "timestamp": datetime.utcnow()
            }
        
        logger.info(f"Verification complete: {aggregated.get('success', False)}")
        return aggregated
    
    def process_batch(
        self,
        articles: List[Dict[str, Any]],
        batch_size: int = 10
    ) -> Dict[str, Any]:
        """
        Process multiple articles in batch
        
        Args:
            articles: List of article dictionaries
            batch_size: Number of articles to process in parallel
        
        Returns:
            Batch processing results
        """
        logger.info(f"Processing batch of {len(articles)} articles")
        self.metrics["workflows_executed"] += 1
        
        # Get workflow steps
        workflow = self.workflows.batch_processing_workflow(articles, batch_size)
        
        # Execute workflow
        results = self.orchestrate_workflow(workflow, use_group_chat=False)
        
        # Aggregate results
        aggregated = self._aggregate_batch_results(results, articles)
        
        logger.info(f"Batch processing complete: {len(articles)} articles")
        return aggregated
    
    def process_real_time_update(
        self,
        article_id: str,
        update_type: str
    ) -> Dict[str, Any]:
        """
        Process real-time update (breaking news, trending, etc.)
        
        Args:
            article_id: Article ID
            update_type: Type of update ("breaking_news", "trending", "credibility")
        
        Returns:
            Update results
        """
        logger.info(f"Processing real-time update: {update_type} for {article_id}")
        self.metrics["workflows_executed"] += 1
        
        # Get workflow steps
        workflow = self.workflows.real_time_update_workflow(article_id, update_type)
        
        if not workflow:
            logger.warning(f"Unknown update type: {update_type}")
            return {"success": False, "error": f"Unknown update type: {update_type}"}
        
        # Execute workflow
        results = self.orchestrate_workflow(workflow, use_group_chat=False)
        
        # Aggregate results
        aggregated = {
            "success": all(r is not None for r in results.values()),
            "update_type": update_type,
            "article_id": article_id,
            "results": results,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        logger.info(f"Real-time update complete: {update_type}")
        return aggregated
    
    def _generate_cache_key(self, workflow_type: str, data: Dict[str, Any]) -> str:
        """Generate cache key from workflow type and data"""
        key_data = {
            "type": workflow_type,
            "data": data
        }
        key_string = json.dumps(key_data, sort_keys=True)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def _aggregate_article_results(
        self,
        results: Dict[str, Any],
        article: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Aggregate results from article processing workflow"""
        return {
            "success": all(r is not None for r in results.values()),
            "article_id": article.get("id"),
            "article_title": article.get("title"),
            "source_verification": results.get("source_verification"),
            "credibility": results.get("credibility_analysis"),
            "sentiment": results.get("sentiment_analysis"),
            "category": results.get("category_classification"),
            "breaking_news": results.get("breaking_news_detection"),
            "trends": results.get("trend_analysis"),
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def _aggregate_verification_results(
        self,
        results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Aggregate results from verification workflow"""
        return {
            "success": all(r is not None for r in results.values()),
            "fact_checking": results.get("fact_checking"),
            "source_verification": results.get("source_verification"),
            "credibility": results.get("credibility_analysis"),
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def _aggregate_batch_results(
        self,
        results: Dict[str, Any],
        articles: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Aggregate results from batch processing workflow"""
        successful = sum(1 for r in results.values() if r is not None)
        return {
            "success": successful > 0,
            "total_articles": len(articles),
            "processed": successful,
            "results": results,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def clear_cache(self, older_than: Optional[timedelta] = None):
        """
        Clear result cache
        
        Args:
            older_than: Clear entries older than this (None = clear all)
        """
        if older_than is None:
            self.result_cache.clear()
            logger.info("Cleared all cache entries")
        else:
            cutoff = datetime.utcnow() - older_than
            keys_to_remove = [
                key for key, value in self.result_cache.items()
                if value["timestamp"] < cutoff
            ]
            for key in keys_to_remove:
                del self.result_cache[key]
            logger.info(f"Cleared {len(keys_to_remove)} cache entries")
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get coordinator metrics and statistics"""
        return {
            **self.metrics,
            "cache_size": len(self.result_cache),
            "registered_agents": len(self.registered_agents),
            "agent_list": list(self.registered_agents.keys())
        }
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        if not self.result_cache:
            return {
                "size": 0,
                "oldest_entry": None,
                "newest_entry": None
            }
        
        timestamps = [entry["timestamp"] for entry in self.result_cache.values()]
        return {
            "size": len(self.result_cache),
            "oldest_entry": min(timestamps).isoformat(),
            "newest_entry": max(timestamps).isoformat()
        }
    
    def shutdown(self):
        """Shutdown coordinator and cleanup"""
        logger.info("Shutting down coordinator")
        self.executor.shutdown(wait=True)
        self.registered_agents.clear()
        self.result_cache.clear()
        logger.info("Coordinator shutdown complete")


# Global coordinator instance
coordinator = CoordinatorAgent()

