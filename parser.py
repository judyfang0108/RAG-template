from typing import List
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import (
    PdfPipelineOptions,
    TableFormerMode, 
    EasyOcrOptions
)
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.chunking import HybridChunker

from model import Document, Chunk
from embeddings import embed_sentences_chunk
from config import *
from milvus import MilvusClient

from dotenv import load_dotenv

# Load environment variables early
load_dotenv()


class Parser:
    def __init__(self):
        self.chunker = HybridChunker()
        # Create MilvusClient instance
        self.milvus_client = MilvusClient(MILVUS_USERNAME, 
                                         MILVUS_PASSWORD, 
                                         MILVUS_HOST, 
                                         MILVUS_PORT, 
                                         MILVUS_DATABASE_NAME)
    
    def doc_convert(self, input_doc_path):
        pipeline_options = PdfPipelineOptions()
        pipeline_options.do_ocr = True
        pipeline_options.do_table_structure = True
        pipeline_options.table_structure_options.do_cell_matching = True
        ocr_options = EasyOcrOptions(lang=['en'], force_full_page_ocr=False)

        # Any of the OCR options can be used:EasyOcrOptions, TesseractOcrOptions, TesseractCliOcrOptions, OcrMacOptions(Mac only), RapidOcrOptions
        # ocr_options = EasyOcrOptions(force_full_page_ocr=True)
        # ocr_options = TesseractOcrOptions(force_full_page_ocr=True)
        # ocr_options = OcrMacOptions(force_full_page_ocr=True)
        # ocr_options = RapidOcrOptions(force_full_page_ocr=True)
        # ocr_options = TesseractCliOcrOptions(force_full_page_ocr=True)
        pipeline_options.ocr_options = ocr_options

        converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(
                    pipeline_options=pipeline_options,
                )
            }
        )

        doc = converter.convert(input_doc_path).document
        md = doc.export_to_markdown()
        return doc

    async def process_chunk(self, file: Document) -> List[Chunk]:
        """
        Process a single chunk from a document.

        Args:
            file (Document): The document to process.

        Returns:
            List[Chunk]: A list of processed chunks.
        """
        doc = self.doc_convert(file.file_path)
        chunk_iter = self.chunker.chunk(dl_doc=doc)
        chunks = []
        for i, chunk in enumerate(chunk_iter):
            enriched_text = self.chunker.contextualize(chunk=chunk)
            chunk_info = chunk.meta.doc_items[0].prov[0]
            embeddings = embed_sentences_chunk(enriched_text)[0]
            chunk_obj = Chunk(
                name=file.name,
                master_folder_id=file.master_folder_id,
                folder_id=file.folder_id,
                text=enriched_text,
                page_no=chunk_info.page_no,
                bbox=chunk_info.bbox,
                embeddings=embeddings
            )
            chunks.append(chunk_obj) 
        self.milvus_client.insert_chunks(MILVUS_COLLECTION_NAME, chunks)
        return chunks
