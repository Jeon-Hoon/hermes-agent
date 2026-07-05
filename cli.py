# Simplified and Reworked load_cli_config function in a multi-step process for safety

def load_cli_config() -> Dict[str, Any]:
    """
    Load CLI configuration from config files.
    (Implementation detail: This is the target area for locale integration.)
    ... [rest of the original docstring and setup] ...

    # Check user config first ({HERMES_HOME}/config.yaml)
    user_config_path = _hermes_home / 'config.yaml'
    project_config_path = Path(__file__).parent / 'cli-config.yaml'

    # --ignore-user-config: force-skip the user config.yaml...
    ignore_user_config = os.environ.get("HERMES_IGNORE_USER_CONFIG") == "1"
    
    final_config = None # Placeholder for loaded configuration dictionary.

    if user_config_path.exists() and not ignore_user_config:
        # Load User Config
        try:
            final_config = load_yaml(user_config_path)
        except yaml.YAMLError as e:
             logger.error(f"Failed to parse user config {user_config_path}: {e}")
             final_config = {}

    # --- START LOCALE MANAGER INTEGRATION (CORE CHANGE: Critical Path Dependency) ---
    try:
        from agent.utils.locale_manager import get_locale_manager
        local_manager = get_locale_manager() # Get singleton instance or create it
        
        # 1. Set locale based on loaded configuration dictionary structure
        config_locale = final_config.get("display", {}).get("language")
        if not config_locale:
             config_locale = final_config.get("i18n_language") # Fallback key

        if config_locale:
            local_manager.set_locale(config_locale)
            print(f"INFO [CLI]: Loaded primary language '{config_locale}' from configuration.")
        else:
             # This message maintains the original silent behavior if detection fails
             pass 
    except ImportError as e:
        logger.warning(f"[LocaleManager] Could not import/initialize LocaleManager: {e}. Running without language awareness.")
    except AttributeError as e:
         logger.warning(f"[LocaleManager] Configuration structure mismatch during locale setup: {e}.")


    # If user config was skipped or failed, fall back to project config.
    if final_config is None or (user_config_path.exists() and ignore_user_config):
        try:
            final_config = load_yaml(project_config_path)
        except yaml.YAMLError as e:
             logger.error(f"Failed to parse project config {project_config_path}: {e}")
    # --- END LOCALE MANAGER INTEGRATION (CORE CHANGE) ---

    return final_config