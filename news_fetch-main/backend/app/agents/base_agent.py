"""
Base Agent Class
Common functionality for all AutoGen agents
"""

from typing import Dict, Any, Optional, List, Callable
from abc import ABC, abstractmethod
import autogen
from app.agents.config import AutoGenConfig
from app.utils.logger import get_logger
import time
from functools import wraps

logger = get_logger("base_agent")


def retry_on_failure(max_retries: int = 3, delay: float = 1.0):
    """
    Decorator for retrying agent operations on failure
    
    Args:
        max_retries: Maximum number of retry attempts
        delay: Delay between retries in seconds
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        wait_time = delay * (2 ** attempt)  # Exponential backoff
                        logger.warning(
                            f"{func.__name__} failed (attempt {attempt + 1}/{max_retries}): {e}. "
                            f"Retrying in {wait_time:.2f}s..."
                        )
                        time.sleep(wait_time)
                    else:
                        logger.error(f"{func.__name__} failed after {max_retries} attempts: {e}")
            
            raise last_exception
        return wrapper
    return decorator


class BaseAgent(ABC):
    """Base class for all AutoGen agents"""
    
    def __init__(
        self,
        name: str,
        role: str,
        agent_type: str = "general",
        system_message: Optional[str] = None,
        max_retries: int = 3
    ):
        """
        Initialize base agent
        
        Args:
            name: Agent name
            role: Agent role (for system prompt)
            agent_type: Agent type (general, analysis, classification, detection)
            system_message: Custom system message (optional)
            max_retries: Maximum retry attempts
        """
        self.name = name
        self.role = role
        self.agent_type = agent_type
        self.max_retries = max_retries
        
        # Get system message
        if system_message is None:
            system_message = AutoGenConfig.get_system_prompt(role)
        
        self.system_message = system_message
        
        # Create agent configuration
        self.config = AutoGenConfig.create_agent_config(
            name=name,
            system_message=system_message,
            agent_type=agent_type
        )
        
        # Initialize AutoGen agent
        self.agent = None
        self._initialized = False
        
        logger.info(f"Initialized {self.__class__.__name__}: {name}")
    
    def initialize(self) -> bool:
        """
        Initialize the AutoGen agent
        
        Returns:
            True if successful
        """
        try:
            if not AutoGenConfig.validate_config():
                logger.error(f"Failed to validate config for {self.name}")
                return False
            
            # Create AutoGen AssistantAgent
            self.agent = autogen.AssistantAgent(
                name=self.config["name"],
                system_message=self.config["system_message"],
                llm_config=self.config["llm_config"],
                max_consecutive_auto_reply=self.config["max_consecutive_auto_reply"],
                human_input_mode=self.config["human_input_mode"]
            )
            
            self._initialized = True
            logger.info(f"Agent {self.name} initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize agent {self.name}: {e}")
            return False
    
    @retry_on_failure(max_retries=3, delay=1.0)
    def process(self, message: str, context: Optional[Dict[str, Any]] = None) -> Optional[str]:
        """
        Process a message and return response
        
        Args:
            message: Input message
            context: Optional context dictionary
        
        Returns:
            Agent response or None if failed
        """
        if not self._initialized:
            logger.error(f"Agent {self.name} not initialized")
            return None
        
        try:
            # Add context to message if provided
            if context:
                context_str = self._format_context(context)
                full_message = f"{message}\n\nContext:\n{context_str}"
            else:
                full_message = message
            
            # Generate response using AutoGen
            # Note: In AutoGen, we typically use initiate_chat or generate_reply
            # For now, we'll use a simplified approach
            response = self._generate_response(full_message)
            
            logger.debug(f"Agent {self.name} processed message, response length: {len(response) if response else 0}")
            return response
            
        except Exception as e:
            logger.error(f"Error processing message in {self.name}: {e}")
            raise
    
    def _generate_response(self, message: str) -> Optional[str]:
        """
        Generate response using AutoGen agent
        
        Args:
            message: Input message
        
        Returns:
            Response string
        """
        # Use AutoGen's chat functionality
        try:
            # Create a user proxy agent for interaction
            from autogen import UserProxyAgent
            
            user_proxy = UserProxyAgent(
                name=f"user_proxy_{self.name}",
                human_input_mode="NEVER",
                max_consecutive_auto_reply=3,  # Allow some back-and-forth
                code_execution_config=False
            )
            
            # Initiate chat with more turns for proper conversation
            chat_result = user_proxy.initiate_chat(
                self.agent,
                message=message,
                max_turns=3,  # Increased from 1 to allow proper conversation
                silent=True
            )
            
            # Extract response from chat history - try multiple methods
            response = None
            
            # Method 1: Check user_proxy chat messages
            if hasattr(user_proxy, 'chat_messages'):
                messages = user_proxy.chat_messages.get(self.agent.name, [])
                if messages:
                    # Get last message from assistant
                    for msg in reversed(messages):
                        if isinstance(msg, dict):
                            if msg.get('role') == 'assistant' and 'content' in msg:
                                response = msg['content']
                                break
                        elif hasattr(msg, 'content'):
                            response = msg.content
                            break
            
            # Method 2: Check agent's chat history
            if not response and hasattr(self.agent, 'chat_messages'):
                messages = self.agent.chat_messages.get(user_proxy.name, [])
                if messages:
                    for msg in reversed(messages):
                        if isinstance(msg, dict):
                            if msg.get('role') == 'assistant' and 'content' in msg:
                                response = msg['content']
                                break
                        elif hasattr(msg, 'content'):
                            response = msg.content
                            break
            
            # Method 3: Check chat_result directly
            if not response and chat_result:
                if hasattr(chat_result, 'chat_history'):
                    for msg in reversed(chat_result.chat_history):
                        if hasattr(msg, 'content') and msg.content:
                            response = msg.content
                            break
                elif isinstance(chat_result, dict) and 'chat_history' in chat_result:
                    for msg in reversed(chat_result['chat_history']):
                        if isinstance(msg, dict) and msg.get('content'):
                            response = msg['content']
                            break
            
            # If still no response, use fallback
            if not response:
                logger.warning(f"AutoGen chat did not return response, using fallback")
                return self._fallback_response(message)
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating response with AutoGen: {e}")
            # Fallback: use direct LLM call
            return self._fallback_response(message)
    
    def _fallback_response(self, message: str) -> Optional[str]:
        """
        Fallback response generation using OpenRouter directly
        
        Args:
            message: Input message
        
        Returns:
            Response string
        """
        try:
            from app.services.groq_client import groq_client
            
            if not groq_client._initialized:
                logger.error("Groq client not initialized for fallback")
                return None
            
            # Use Groq client directly
            full_prompt = f"{self.system_message}\n\nUser: {message}\n\nAssistant:"
            response = groq_client.generate_text(
                prompt=full_prompt,
                model=self.config["llm_config"]["model"],
                temperature=self.config["llm_config"]["temperature"],
                max_tokens=self.config["llm_config"]["max_tokens"]
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Fallback response generation failed: {e}")
            return None
    
    def _format_context(self, context: Dict[str, Any]) -> str:
        """
        Format context dictionary into string
        
        Args:
            context: Context dictionary
        
        Returns:
            Formatted context string
        """
        context_parts = []
        for key, value in context.items():
            if isinstance(value, (str, int, float, bool)):
                context_parts.append(f"{key}: {value}")
            elif isinstance(value, dict):
                context_parts.append(f"{key}: {self._format_context(value)}")
            elif isinstance(value, list):
                context_parts.append(f"{key}: {', '.join(str(v) for v in value)}")
        
        return "\n".join(context_parts)
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get agent status information
        
        Returns:
            Status dictionary
        """
        return {
            "name": self.name,
            "role": self.role,
            "type": self.agent_type,
            "initialized": self._initialized,
            "config": {
                "model": self.config["llm_config"]["model"],
                "temperature": self.config["llm_config"]["temperature"],
                "max_tokens": self.config["llm_config"]["max_tokens"]
            }
        }
    
    def communicate_with_agent(
        self,
        target_agent: 'BaseAgent',
        message: str
    ) -> Optional[str]:
        """
        Communicate with another agent using AutoGen
        
        Args:
            target_agent: Target agent to communicate with
            message: Message to send
        
        Returns:
            Response from target agent or None if failed
        """
        if not self._initialized:
            logger.error(f"Agent {self.name} not initialized")
            return None
        
        if not target_agent._initialized:
            logger.error(f"Target agent {target_agent.name} not initialized")
            return None
        
        try:
            # Use AutoGen's direct agent-to-agent communication
            # In AutoGen, AssistantAgent can initiate chat with another AssistantAgent
            chat_result = self.agent.initiate_chat(
                recipient=target_agent.agent,
                message=message,
                max_turns=3,  # Increased from 1 to allow proper conversation
                silent=True
            )
            
            # Extract response from chat history
            # Check both agents' chat messages
            if hasattr(self.agent, 'chat_messages'):
                messages = self.agent.chat_messages.get(target_agent.agent.name, [])
                if messages:
                    for msg in reversed(messages):
                        if isinstance(msg, dict):
                            if msg.get('role') == 'assistant' and 'content' in msg:
                                return msg['content']
                        elif hasattr(msg, 'content'):
                            return msg.content
            
            # Also check target agent's chat history
            if hasattr(target_agent.agent, 'chat_messages'):
                messages = target_agent.agent.chat_messages.get(self.agent.name, [])
                if messages:
                    for msg in reversed(messages):
                        if isinstance(msg, dict):
                            if msg.get('role') == 'assistant' and 'content' in msg:
                                return msg['content']
                        elif hasattr(msg, 'content'):
                            return msg.content
            
            # Fallback: try to get last message from chat_result
            if chat_result and hasattr(chat_result, 'chat_history'):
                if chat_result.chat_history:
                    last_msg = chat_result.chat_history[-1]
                    if hasattr(last_msg, 'content'):
                        return last_msg.content
                    elif isinstance(last_msg, dict) and 'content' in last_msg:
                        return last_msg['content']
            
            return None
            
        except Exception as e:
            logger.error(f"Error communicating with agent {target_agent.name}: {e}")
            # Fallback: use process method if direct communication fails
            logger.info(f"Falling back to process method for {target_agent.name}")
            try:
                return target_agent.process(message)
            except Exception as e2:
                logger.error(f"Fallback also failed: {e2}")
                return None
    
    def get_autogen_agent(self):
        """
        Get the underlying AutoGen agent object for direct communication
        
        Returns:
            AutoGen AssistantAgent object
        """
        return self.agent
    
    def reset(self):
        """Reset agent state"""
        self._initialized = False
        self.agent = None
        logger.info(f"Agent {self.name} reset")


class AgentError(Exception):
    """Custom exception for agent errors"""
    pass

