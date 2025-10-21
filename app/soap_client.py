import os
import logging
from zeep import Client
from zeep.transports import Transport
from requests import Session
from datetime import datetime
import base64

logger = logging.getLogger(__name__)

class KofopSoapClient:
    """
    SOAP client for the KOFOP service based on the WSDL definition.
    Handles all SOAP operations defined in biir_api/info.wsdl
    """
    
    def __init__(self, wsdl_url=None, timeout=30):
        """
        Initialize the SOAP client.
        
        Args:
            wsdl_url: URL or path to the WSDL file
            timeout: Request timeout in seconds
        """
        if wsdl_url is None:
            # Use local WSDL file from the workspace
            wsdl_url = os.path.join(os.path.dirname(__file__), '..', 'biir_api', 'info.wsdl')
        
        # Configure session with timeout and proxy settings
        session = Session()
        session.timeout = timeout
        
        # Add proxy settings if configured
        if os.getenv('HTTP_PROXY'):
            session.proxies = {
                'http': os.getenv('HTTP_PROXY'),
                'https': os.getenv('HTTPS_PROXY', os.getenv('HTTP_PROXY'))
            }
        
        transport = Transport(session=session)
        
        try:
            self.client = Client(wsdl=wsdl_url, transport=transport)
            logger.info(f"SOAP client initialized with WSDL: {wsdl_url}")
        except Exception as e:
            logger.error(f"Failed to initialize SOAP client: {e}")
            raise
    
    def _create_auth_params(self, adkod=None, t_nev=None, t_anyja_neve=None, 
                           t_szuletesi_hely=None, t_szuletesi_datum=None):
        """
        Create authentication parameters object.
        
        Args:
            adkod: Tax identification code
            t_nev: Person's name
            t_anyja_neve: Mother's name
            t_szuletesi_hely: Place of birth
            t_szuletesi_datum: Date of birth (datetime object or string)
        
        Returns:
            Authentication parameters dictionary
        """
        params = {}
        
        if adkod:
            params['adkod'] = adkod
        if t_nev:
            params['tNev'] = t_nev
        if t_anyja_neve:
            params['tAnyjaNeve'] = t_anyja_neve
        if t_szuletesi_hely:
            params['tSzuletesiHely'] = t_szuletesi_hely
        if t_szuletesi_datum:
            if isinstance(t_szuletesi_datum, str):
                params['tSzuletesiDatum'] = datetime.fromisoformat(t_szuletesi_datum).date()
            else:
                params['tSzuletesiDatum'] = t_szuletesi_datum
        
        return params
    
    def lekeres(self, proc_tipus, tartalom, to_blr_id=None, **auth_params):
        """
        Execute a query/search operation.
        
        Args:
            proc_tipus: Process type (long)
            tartalom: Content (XML string)
            to_blr_id: Target BLR ID (optional, long)
            **auth_params: Authentication parameters
        
        Returns:
            Response containing procKod (process code)
        """
        try:
            request_data = self._create_auth_params(**auth_params)
            request_data['procTipus'] = proc_tipus
            request_data['tartalom'] = tartalom
            
            if to_blr_id is not None:
                request_data['toBlrId'] = to_blr_id
            
            response = self.client.service.lekeres(**request_data)
            logger.info(f"lekeres successful, procKod: {response.procKod}")
            return response
        except Exception as e:
            logger.error(f"lekeres failed: {e}")
            raise
    
    def dokumentum_letoltes(self, dokumentum_azonosito, dokumentum_statusz=None, **auth_params):
        """
        Download a document.
        
        Args:
            dokumentum_azonosito: Document identifier (required string)
            dokumentum_statusz: Document status (optional, from dokumentumStatuszKofop enum)
            **auth_params: Authentication parameters
        
        Returns:
            Response containing dokumentumTartalom (base64) and filename
        """
        try:
            request_data = self._create_auth_params(**auth_params)
            request_data['dokumentumAzonosito'] = dokumentum_azonosito
            
            if dokumentum_statusz:
                request_data['dokumentumStatusz'] = dokumentum_statusz
            
            response = self.client.service.dokumentumLetoltes(**request_data)
            logger.info(f"Document downloaded: {response.filename}")
            return response
        except Exception as e:
            logger.error(f"dokumentumLetoltes failed: {e}")
            raise
    
    def hatarozat_lajstrom(self, to_blr_id, filename, file_content, tartalom, 
                          metaadatok=None, **auth_params):
        """
        Register a decision document.
        
        Args:
            to_blr_id: Target BLR ID (long)
            filename: File name (required string)
            file_content: File content (base64 encoded bytes)
            tartalom: Content description (required string)
            metaadatok: List of metadata dicts with 'kulcs' and 'ertek' keys
            **auth_params: Authentication parameters
        
        Returns:
            Response containing procKod
        """
        try:
            request_data = self._create_auth_params(**auth_params)
            request_data['toBlrId'] = to_blr_id
            request_data['filename'] = filename
            request_data['file'] = file_content
            request_data['tartalom'] = tartalom
            
            if metaadatok:
                request_data['metaadatok'] = metaadatok
            
            response = self.client.service.hatarozatLajstrom(**request_data)
            logger.info(f"hatarozatLajstrom successful, procKod: {response.procKod}")
            return response
        except Exception as e:
            logger.error(f"hatarozatLajstrom failed: {e}")
            raise
    
    def bejovo_irat_lajstrom(self, to_blr_id, filename, file_content, tartalom,
                            metaadatok=None, **auth_params):
        """
        Register an incoming document.
        
        Args:
            to_blr_id: Target BLR ID (long)
            filename: File name (required string)
            file_content: File content (base64 encoded bytes)
            tartalom: Content description (required string)
            metaadatok: List of metadata dicts with 'kulcs' and 'ertek' keys
            **auth_params: Authentication parameters
        
        Returns:
            Response containing procKod
        """
        try:
            request_data = self._create_auth_params(**auth_params)
            request_data['toBlrId'] = to_blr_id
            request_data['filename'] = filename
            request_data['file'] = file_content
            request_data['tartalom'] = tartalom
            
            if metaadatok:
                request_data['metaadatok'] = metaadatok
            
            response = self.client.service.bejovoIratLajstrom(**request_data)
            logger.info(f"bejovoIratLajstrom successful, procKod: {response.procKod}")
            return response
        except Exception as e:
            logger.error(f"bejovoIratLajstrom failed: {e}")
            raise
    
    def bejovo_irat_lajstrom_melleklettel(self, to_blr_id, filename, file_content,
                                         tartalom, mellekletek=None, metaadatok=None,
                                         **auth_params):
        """
        Register an incoming document with attachments.
        
        Args:
            to_blr_id: Target BLR ID (long)
            filename: Main file name (required string)
            file_content: Main file content (base64 encoded bytes)
            tartalom: Content description (required string)
            mellekletek: List of attachment dicts with 'filename', 'file', and optional 'metaadatok'
            metaadatok: List of metadata dicts for main document
            **auth_params: Authentication parameters
        
        Returns:
            Response containing procKod
        """
        try:
            request_data = self._create_auth_params(**auth_params)
            request_data['toBlrId'] = to_blr_id
            request_data['filename'] = filename
            request_data['file'] = file_content
            request_data['tartalom'] = tartalom
            
            if metaadatok:
                request_data['metaadatok'] = metaadatok
            
            if mellekletek:
                request_data['mellekletek'] = mellekletek
            
            response = self.client.service.bejovoIratLajstromMelleklettel(**request_data)
            logger.info(f"bejovoIratLajstromMelleklettel successful, procKod: {response.procKod}")
            return response
        except Exception as e:
            logger.error(f"bejovoIratLajstromMelleklettel failed: {e}")
            raise
    
    def melleklet_feltoltes(self, to_blr_id, filename, file_content, tartalom,
                           metaadatok=None, **auth_params):
        """
        Upload an attachment.
        
        Args:
            to_blr_id: Target BLR ID (long)
            filename: File name (required string)
            file_content: File content (base64 encoded bytes)
            tartalom: Content description (required string)
            metaadatok: List of metadata dicts
            **auth_params: Authentication parameters
        
        Returns:
            Response containing procKod
        """
        try:
            request_data = self._create_auth_params(**auth_params)
            request_data['toBlrId'] = to_blr_id
            request_data['filename'] = filename
            request_data['file'] = file_content
            request_data['tartalom'] = tartalom
            
            if metaadatok:
                request_data['metaadatok'] = metaadatok
            
            response = self.client.service.mellekletFeltoltes(**request_data)
            logger.info(f"mellekletFeltoltes successful, procKod: {response.procKod}")
            return response
        except Exception as e:
            logger.error(f"mellekletFeltoltes failed: {e}")
            raise
    
    def sorszam_foglalas(self, proc_tipus, tartalom, to_blr_id=None, **auth_params):
        """
        Reserve a serial number.
        
        Args:
            proc_tipus: Process type (long)
            tartalom: Content (XML string)
            to_blr_id: Target BLR ID (optional, long)
            **auth_params: Authentication parameters
        
        Returns:
            Response containing procKod
        """
        try:
            request_data = self._create_auth_params(**auth_params)
            request_data['procTipus'] = proc_tipus
            request_data['tartalom'] = tartalom
            
            if to_blr_id is not None:
                request_data['toBlrId'] = to_blr_id
            
            response = self.client.service.sorszamFoglalas(**request_data)
            logger.info(f"sorszamFoglalas successful, procKod: {response.procKod}")
            return response
        except Exception as e:
            logger.error(f"sorszamFoglalas failed: {e}")
            raise
    
    def poll(self, proc_kod):
        """
        Poll for the status of an asynchronous operation.
        
        Args:
            proc_kod: Process code returned from previous operation (long)
        
        Returns:
            Response containing valasz (response string), valaszKod (status), and hibaKod (error code)
        """
        try:
            response = self.client.service.poll(procKod=proc_kod)
            logger.info(f"Poll result for {proc_kod}: {response.valaszKod}")
            return response
        except Exception as e:
            logger.error(f"poll failed: {e}")
            raise