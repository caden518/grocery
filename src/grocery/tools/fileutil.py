import os 

def read_file_content(file_path: str) -> str:
    """
    读取文件内容并返回文本
    支持的文件格式: txt, markdown, doc, docx, pdf
    
    Args:
        file_path: 文件的完整路径
        
    Returns:
        str: 文件的文本内容
        
    Raises:
        FileNotFoundError: 文件不存在
        ValueError: 不支持的文格式
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在: {file_path}")
    
    file_ext = os.path.splitext(file_path)[1].lower()
    
    try:
        # 处理 txt 和 markdown 文件
        if file_ext in ['.txt', '.md', '.markdown']:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        
        # 处理 docx 文件
        elif file_ext == '.docx':
            from docx import Document
            doc = Document(file_path)
            return '\n'.join([paragraph.text for paragraph in doc.paragraphs])
        
        elif file_ext == '.doc':
            import subprocess
            # doc 格式需要使用 antiword 或其他工具转换
            # 这里使用 python-docx2txt 作为备选方案
            try:
                import docx2txt
                return docx2txt.process(file_path)
            except ImportError:
                raise ValueError("处理 .doc 文件需要安装 docx2txt: pip install docx2txt")
        
        elif file_ext == '.pdf':
            import PyPDF2
            text = []
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                for page in pdf_reader.pages:
                    text.append(page.extract_text())
            return '\n'.join(text)
        
        else:
            raise ValueError(f"不支持的文件格式: {file_ext}")
            
    except Exception as e:
        raise Exception(f"读取文件失败: {str(e)}")


def read_file_content_langchain(file_path: str) -> str:
    """
    使用 UnstructuredFileLoader 统一读取各种格式的文件
    
    Args:
        file_path: 文件完整路径
        
    Returns:
        str: 文件内容
        
    Raises:
        FileNotFoundError: 文件不存在
        Exception: 读取文件失败
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在: {file_path}")
    
    try:
        from langchain_community.document_loaders import UnstructuredFileLoader
        
        loader = UnstructuredFileLoader(file_path)
        documents = loader.load()
        
        # 合并所有文档内容
        content = '\n'.join([doc.page_content for doc in documents])
        return content
    except Exception as e:
        raise Exception(f"读取文件失败: {str(e)}")