from flask import Blueprint, request, jsonify
from models import db, Item

item_bp = Blueprint('item', __name__, url_prefix='/api')

@item_bp.route('/items', methods=['GET'])
def get_items():
    """Get all items"""
    try:
        items = Item.query.all()
        return jsonify([item.to_dict() for item in items]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@item_bp.route('/items/<int:item_id>', methods=['GET'])
def get_item(item_id):
    """Get a specific item by ID"""
    try:
        item = Item.query.get(item_id)
        if not item:
            return jsonify({'error': 'Item not found'}), 404
        return jsonify(item.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@item_bp.route('/items', methods=['POST'])
def create_item():
    """Create a new item"""
    try:
        data = request.get_json()

        if not data or not data.get('name'):
            return jsonify({'error': 'Item name is required'}), 400

        new_item = Item(
            name=data['name'],
            type=data.get('type'),
            color=data.get('color'),
            description=data.get('description'),
            image_url=data.get('image_url')
        )

        db.session.add(new_item)
        db.session.commit()

        return jsonify(new_item.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@item_bp.route('/items/<int:item_id>', methods=['PUT'])
def update_item(item_id):
    """Update an existing item"""
    try:
        item = Item.query.get(item_id)
        if not item:
            return jsonify({'error': 'Item not found'}), 404

        data = request.get_json()

        if data.get('name'):
            item.name = data['name']
        if data.get('type') is not None:
            item.type = data['type']
        if data.get('color') is not None:
            item.color = data['color']
        if data.get('description') is not None:
            item.description = data['description']
        if data.get('image_url') is not None:
            item.image_url = data['image_url']

        db.session.commit()
        return jsonify(item.to_dict()), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@item_bp.route('/items/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    """Delete an item"""
    try:
        item = Item.query.get(item_id)
        if not item:
            return jsonify({'error': 'Item not found'}), 404

        db.session.delete(item)
        db.session.commit()
        return jsonify({'message': 'Item deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
