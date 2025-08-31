def validate_file_extension(filename, allowed_extensions=['.xlsx']):
    """Проверяет расширение файла."""
    return any(filename.endswith(ext) for ext in allowed_extensions)