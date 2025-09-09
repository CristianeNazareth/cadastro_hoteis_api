from flask_restful import Resource, reqparse
from models.hotel import HotelModel
from flask_jwt_extended import jwt_required
import sqlite3
from resources.filtros import normalize_path_params, consulta_sem_cidade, consulta_com_cidade
from models.site import SiteModel

# path /hoteis?cidade=Rio de Janeiro&estrelas_min=4&diaria_max=400
path_params = reqparse.RequestParser()
path_params.add_argument('cidade', type=str, required=False, location='args')
path_params.add_argument('estrelas_min', type=float,
                         required=False, location='args')
path_params.add_argument('estrelas_max', type=float,
                         required=False, location='args')
path_params.add_argument('diaria_min', type=float,
                         required=False, location='args')
path_params.add_argument('diaria_max', type=float,
                         required=False, location='args')
path_params.add_argument('limit', type=float, required=False, location='args')
path_params.add_argument('offset', type=float, required=False, location='args')


class Hoteis(Resource):
    def get(self):
        connection = sqlite3.connect('./banco.db')
        cursor = connection.cursor()

        dados = path_params.parse_args()

        dados_validos = {chave: dados[chave]
                         for chave in dados if dados[chave] is not None}
        parametros = normalize_path_params(**dados_validos)

        # resultado = None
        if not parametros.get('cidade'): # if parametros['cidade'] == None:
            # del parametros['cidade']
            consulta = consulta_sem_cidade
            tupla = tuple([parametros[chave] for chave in parametros])
            # print(consulta)
            # print(tupla)
            resultado = cursor.execute(consulta, tupla)
        else:
            consulta = consulta_com_cidade
            tupla = tuple([parametros[chave] for chave in parametros])
            resultado = cursor.execute(consulta, tupla)

        hoteis = []
        for linha in resultado:
            print(linha)
            hoteis.append({
                'hotel_id': linha[0],
                'nome': linha[1],
                'estrelas': linha[2],
                'diaria': linha[3],
                'cidade': linha[4],
                'site_id': linha[5]
            })

        return {'hoteis': hoteis}


class Hotel(Resource):
    argumentos = reqparse.RequestParser()
    argumentos.add_argument('nome', type=str, required=True,
                            help="The field 'nome' cannot be left blank")
    argumentos.add_argument('estrelas', type=float, required=True,
                            help="The field 'estrelas' cannot be left blank")
    argumentos.add_argument('diaria')
    argumentos.add_argument('cidade')
    argumentos.add_argument('site_id', type=int, required=True, help='Every hotel needs to be linked whith a site')

    def get(self, hotel_id):
        hotell = HotelModel.find_hotel(hotel_id)
        if hotell:
            return hotell.json()
        return {'message': 'Hotel not found.'}, 404

    @jwt_required()
    def post(self, hotel_id):
        if HotelModel.find_hotel(hotel_id):
            return {"message": f"Hotel id '{hotel_id}' already exists."}, 400
        dados = Hotel.argumentos.parse_args()
        hotel_objeto = HotelModel(hotel_id, **dados)

        if not SiteModel.find_by_id(dados['site_id']):
            return {'message': 'The hotel must be associated to a valid site id'}, 400
            
        try:
            hotel_objeto.save_hotel()
        except:
            return {'mensage': 'An internal error ocurred trying to save hotel'}, 500
        return hotel_objeto.json()

    @jwt_required()
    def put(self, hotel_id):
        dados = Hotel.argumentos.parse_args()
        hotel_encontrado = HotelModel.find_hotel(hotel_id)
        if hotel_encontrado:
            hotel_encontrado.update_hotel(**dados)
            hotel_encontrado.save_hotel()
            return hotel_encontrado.json(), 200
        hotell = HotelModel(hotel_id, ** dados)
        try:
            hotell.save_hotel()
        except:
            return {'mesage': 'An internal error ocurred trying to save hotel'}, 500
        return hotell.json(), 201

    @jwt_required()
    def delete(self, hotel_id):
        hotel = HotelModel.find_hotel(hotel_id)
        if hotel:
            try:
                hotel.delete_hotel()
            except:
                return {'mensage': 'An error ocurred trying to delete hotel'}, 500
            return {'message': 'Hotel deleted.'}
        return {'message': 'Hotel not found.'}, 404
